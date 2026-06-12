#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Transcripción del corpus con **Mistral OCR**.

Sigue la metodología de la guía ARIANE (notebook Methodologie-de-la-recherche-Numerique):
  subir PDF -> get_signed_url -> client.ocr.process(model='mistral-ocr-latest', ...)
  -> concatenar page.markdown -> guardar .md / .txt / .json (uno por documento).

Uso (desde la carpeta del proyecto `scrappingNada`):

  1) cp mistral_ocr/config.example.json mistral_ocr/config.json
     y pon tu MISTRAL_API_KEY dentro (o expórtala: export MISTRAL_API_KEY=...)
  2) pip install -r mistral_ocr/requirements.txt
  3) python mistral_ocr/transcribe.py            # transcribe los PDF 'flagged' (escaneados/inadecuados)
     python mistral_ocr/transcribe.py --all      # transcribe TODO el corpus (cuidado con el coste)
     python mistral_ocr/transcribe.py --source vigipallia
     python mistral_ocr/transcribe.py --file corpus/sfap/pdf/algun.pdf
     python mistral_ocr/transcribe.py --dry-run  # lista lo que haría, sin llamar a la API

Salida: para cada `corpus/<fuente>/pdf/<doc>.pdf` se crea
        `corpus/<fuente>/mistral/<doc>.md`, `.txt` y `.json`.
Reanudable: omite los que ya tienen salida (salvo --overwrite).
"""
import argparse, csv, glob, json, os, sys, time, traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent          # .../scrappingNada
CONF = Path(__file__).resolve().parent / "config.json"
CONF_EXAMPLE = Path(__file__).resolve().parent / "config.example.json"
VERIF = ROOT / "corpus" / "_VERIFICATION_pdf.csv"


def load_config():
    cfg = {}
    if CONF.exists():
        cfg = json.loads(CONF.read_text(encoding="utf-8"))
    elif CONF_EXAMPLE.exists():
        cfg = json.loads(CONF_EXAMPLE.read_text(encoding="utf-8"))
    # .env (opcional)
    try:
        from dotenv import load_dotenv
        load_dotenv(ROOT / ".env"); load_dotenv(Path(__file__).resolve().parent / ".env")
    except Exception:
        pass
    key = os.environ.get("MISTRAL_API_KEY") or cfg.get("MISTRAL_API_KEY", "")
    cfg["MISTRAL_API_KEY"] = (key or "").strip()
    cfg.setdefault("model", "mistral-ocr-latest")
    cfg.setdefault("include_image_base64", False)
    cfg.setdefault("output_subdir", "mistral")
    cfg.setdefault("formats", ["md", "txt", "json"])
    cfg.setdefault("scope", "flagged")
    cfg.setdefault("max_pages_per_doc", 0)
    cfg.setdefault("request_delay_seconds", 1.5)
    cfg.setdefault("max_retries", 4)
    return cfg


def flagged_pdfs():
    """PDF marcados como inadecuados/escaneados en el informe de verificación."""
    bad = {"EMPTY_NEEDS_OCR", "LOWTEXT_NEEDS_OCR", "NOT_PDF", "SUSPECT_CONTENT"}
    out = []
    if VERIF.exists():
        for r in csv.DictReader(open(VERIF, encoding="utf-8")):
            if r["flag"].split(":")[0] in bad and r.get("is_pdf", "True") != "False":
                out.append(str(ROOT / "corpus" / r["file"]))
    return out


def select_pdfs(args, cfg):
    if args.file:
        return [str(Path(f).resolve()) for f in args.file]
    scope = "all" if args.all else (args.source and "source") or cfg["scope"]
    if scope == "all":
        return sorted(glob.glob(str(ROOT / "corpus" / "**" / "pdf" / "*.pdf"), recursive=True)) + \
               sorted(glob.glob(str(ROOT / "corpus" / "**" / "*.pdf"), recursive=True))
    if scope == "source" or args.source:
        src = args.source
        return sorted(glob.glob(str(ROOT / "corpus" / src / "**" / "*.pdf"), recursive=True))
    if scope == "flagged":
        return flagged_pdfs()
    return []


def out_paths(pdf, cfg):
    pdf = Path(pdf)
    # corpus/<fuente>/.../x.pdf -> corpus/<fuente>/mistral/x.{ext}
    try:
        rel = pdf.relative_to(ROOT / "corpus")
        source = rel.parts[0]
    except ValueError:
        source = "otros"
    d = ROOT / "corpus" / source / cfg["output_subdir"]
    d.mkdir(parents=True, exist_ok=True)
    stem = pdf.stem
    return {ext: d / f"{stem}.{ext}" for ext in ("md", "txt", "json")}


def ocr_one(client, cfg, pdf):
    """Sube el PDF, obtiene signed URL y ejecuta OCR. Devuelve (markdown, raw_dict)."""
    from mistralai import Mistral  # import aquí para que --dry-run no requiera el SDK
    with open(pdf, "rb") as f:
        up = client.files.upload(file={"file_name": Path(pdf).name, "content": f}, purpose="ocr")
    try:
        signed = client.files.get_signed_url(file_id=up.id)
        kwargs = dict(model=cfg["model"],
                      document={"type": "document_url", "document_url": signed.url},
                      include_image_base64=bool(cfg["include_image_base64"]))
        if cfg.get("max_pages_per_doc"):
            kwargs["pages"] = list(range(int(cfg["max_pages_per_doc"])))
        resp = client.ocr.process(**kwargs)
    finally:
        try:
            client.files.delete(file_id=up.id)
        except Exception:
            pass
    # normalizar a dict
    raw = resp.model_dump() if hasattr(resp, "model_dump") else json.loads(resp.json()) if hasattr(resp, "json") else resp
    pages = raw.get("pages", []) if isinstance(raw, dict) else []
    md = "\n\n".join(p.get("markdown", "") for p in pages)
    return md, raw


def main():
    ap = argparse.ArgumentParser(description="Transcripción del corpus con Mistral OCR")
    ap.add_argument("--all", action="store_true", help="transcribir TODO el corpus")
    ap.add_argument("--source", help="solo una fuente: sfap | cnspfv | vigipallia | calameo")
    ap.add_argument("--file", nargs="+", help="rutas concretas de PDF")
    ap.add_argument("--overwrite", action="store_true", help="rehacer aunque ya exista la salida")
    ap.add_argument("--dry-run", action="store_true", help="listar sin llamar a la API")
    args = ap.parse_args()

    cfg = load_config()
    pdfs = [p for p in dict.fromkeys(select_pdfs(args, cfg)) if p.lower().endswith(".pdf") and os.path.exists(p)]
    print(f"PDF seleccionados: {len(pdfs)}  (scope={'all' if args.all else args.source or cfg['scope']})")

    todo = []
    for p in pdfs:
        outs = out_paths(p, cfg)
        if not args.overwrite and outs["txt"].exists() and outs["txt"].stat().st_size > 0:
            continue
        todo.append(p)
    print(f"Pendientes (no transcritos todavía): {len(todo)}")

    if args.dry_run:
        for p in todo:
            print("   ", os.path.relpath(p, ROOT))
        print("\n[dry-run] No se llamó a la API. Estimación de páginas/coste: revisa _VERIFICATION_pdf.csv.")
        return

    if not cfg["MISTRAL_API_KEY"] or cfg["MISTRAL_API_KEY"].startswith("PON-AQUI"):
        sys.exit("ERROR: falta MISTRAL_API_KEY. Edita mistral_ocr/config.json o exporta MISTRAL_API_KEY.")
    try:
        from mistralai import Mistral
    except Exception:
        sys.exit("ERROR: instala el SDK ->  pip install -r mistral_ocr/requirements.txt")

    client = Mistral(api_key=cfg["MISTRAL_API_KEY"])
    manifest = []
    ok = err = 0
    for i, pdf in enumerate(todo, 1):
        rel = os.path.relpath(pdf, ROOT)
        for attempt in range(1, cfg["max_retries"] + 1):
            try:
                md, raw = ocr_one(client, cfg, pdf)
                outs = out_paths(pdf, cfg)
                if "md" in cfg["formats"]:
                    outs["md"].write_text(md, encoding="utf-8")
                if "txt" in cfg["formats"]:
                    outs["txt"].write_text(md, encoding="utf-8")
                if "json" in cfg["formats"]:
                    outs["json"].write_text(json.dumps(raw, ensure_ascii=False, indent=1), encoding="utf-8")
                npages = len(raw.get("pages", [])) if isinstance(raw, dict) else 0
                manifest.append({"pdf": rel, "pages": npages, "chars": len(md), "status": "ok"})
                ok += 1
                print(f"[{i}/{len(todo)}] OK  {npages}p {len(md)}c  {rel}")
                break
            except Exception as e:
                msg = str(e)
                wait = cfg["request_delay_seconds"] * (2 ** (attempt - 1))
                if attempt == cfg["max_retries"]:
                    err += 1
                    manifest.append({"pdf": rel, "pages": 0, "chars": 0, "status": "error: " + msg[:120]})
                    print(f"[{i}/{len(todo)}] ERROR ({attempt}x) {rel} :: {msg[:120]}")
                else:
                    print(f"[{i}/{len(todo)}] retry {attempt} en {wait:.0f}s :: {msg[:80]}")
                    time.sleep(wait)
        time.sleep(cfg["request_delay_seconds"])
        # manifiesto incremental
        man = ROOT / "corpus" / "_MISTRAL_OCR_manifest.csv"
        with open(man, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["pdf", "pages", "chars", "status"]); w.writeheader(); w.writerows(manifest)

    print(f"\n=== Hecho: {ok} transcritos, {err} con error. Manifiesto: corpus/_MISTRAL_OCR_manifest.csv ===")


if __name__ == "__main__":
    main()
