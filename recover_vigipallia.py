#!/usr/bin/env python3
"""Recuperación de documentos primarios VigiPallia bloqueados (403/WAF/bot).
Usa Playwright (navegador real) para sante.gouv / legifrance / has / igas / senat, etc."""
import json, os, re, time
import fitz
from playwright.sync_api import sync_playwright

INSTIT = re.compile(r'(sante\.gouv|solidarites-sante|legifrance|has-sante|igas\.gouv|senat\.fr|ladocumentationfrancaise|ccne-ethique|parlons-fin-de-vie|anesm)', re.I)

cat = json.load(open("corpus/vigipallia/_catalogue.json"))
dl = json.load(open("corpus/vigipallia/_dl_state.json"))
url2n = {}
for c in cat:
    for l in c.get("primary_docs") or []:
        url2n.setdefault(l, c)

def slug(s, n=70): return (re.sub(r'[^\w\-]+', '-', (s or "doc")).strip('-')[:n] or "doc")

# objetivos: institucionales que NO terminaron en pdf
targets = []
for u, c in url2n.items():
    st = dl.get(u, {}).get("status", "")
    if st.startswith("pdf"): continue
    uu = u if u.startswith("http") else "https://" + u
    if INSTIT.search(uu):
        targets.append((uu, u, c))
print(f"Objetivos institucionales a recuperar: {len(targets)}")

rec_pdf = rec_html = still = 0
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36",
                        accept_downloads=True, locale="fr-FR")
    pg = ctx.new_page()
    for uu, ukey, c in targets:
        name = f"{c['rscid']}_{slug(c['titre'])}"
        got = False
        # 1) PDF directo: intentar via request del contexto (lleva cookies/headers del navegador)
        try:
            resp = ctx.request.get(uu, headers={"Referer": c.get("notice_url", "https://vigipallia.parlons-fin-de-vie.fr/")}, timeout=45000)
            body = resp.body()
            ct = resp.headers.get("content-type", "")
            if body[:4] == b"%PDF" or "application/pdf" in ct:
                open(f"corpus/vigipallia/pdf/{name}.pdf", "wb").write(body)
                try:
                    d = fitz.open(f"corpus/vigipallia/pdf/{name}.pdf"); t = "\n".join(x.get_text() for x in d); d.close()
                except Exception:
                    t = ""
                open(f"corpus/vigipallia/txt/{name}.txt", "w", encoding="utf-8").write(t)
                dl[ukey] = {"status": "pdf", "file": name + ".pdf", "chars": len(t), "via": "recover"}
                rec_pdf += 1; got = True; print(f"  PDF  {name[:55]}")
        except Exception as e:
            pass
        # 2) si no es PDF directo, navegar la página (para leyes legifrance, páginas gov)
        if not got:
            try:
                r = pg.goto(uu, wait_until="domcontentloaded", timeout=45000)
                time.sleep(2)
                # ¿la página es en realidad un visor PDF? intentar link .pdf
                html = pg.content()
                mpdf = re.search(r'href="([^"]+\.pdf[^"]*)"', html)
                if mpdf:
                    purl = mpdf.group(1)
                    if purl.startswith("/"):
                        from urllib.parse import urljoin; purl = urljoin(uu, purl)
                    try:
                        resp = ctx.request.get(purl, timeout=45000)
                        if resp.body()[:4] == b"%PDF":
                            open(f"corpus/vigipallia/pdf/{name}.pdf", "wb").write(resp.body())
                            d = fitz.open(f"corpus/vigipallia/pdf/{name}.pdf"); t = "\n".join(x.get_text() for x in d); d.close()
                            open(f"corpus/vigipallia/txt/{name}.txt", "w", encoding="utf-8").write(t)
                            dl[ukey] = {"status": "pdf", "file": name + ".pdf", "chars": len(t), "via": "recover-link"}
                            rec_pdf += 1; got = True; print(f"  PDFlink {name[:50]}")
                    except Exception:
                        pass
                if not got:
                    txt = pg.inner_text("body")
                    txt = re.sub(r'\n{3,}', '\n\n', txt)
                    if len(txt) >= 500 and "enable JavaScript" not in txt:
                        open(f"corpus/vigipallia/txt/{name}_PAGE.txt", "w", encoding="utf-8").write(txt)
                        dl[ukey] = {"status": "html", "chars": len(txt), "via": "recover"}
                        rec_html += 1; got = True; print(f"  HTML {len(txt)}c {name[:50]}")
            except Exception as e:
                pass
        if not got:
            still += 1
            dl[ukey] = {**dl.get(ukey, {}), "recover": "failed"}
        json.dump(dl, open("corpus/vigipallia/_dl_state.json", "w"), ensure_ascii=False)
    b.close()
print(f"\nRecuperados: {rec_pdf} PDF, {rec_html} páginas HTML. Aún sin recuperar: {still}")
