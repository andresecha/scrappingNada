#!/usr/bin/env python3
"""OCR des pages du Lexique mortel (Calaméo) avec tesseract -l fra.
Produit : texte compilé + PDF avec couche texte (sans Ghostscript)."""
import glob, re, subprocess, os, tempfile
import fitz

pages = sorted(glob.glob("corpus/calameo/pages/p*.jpg"),
               key=lambda f: int(re.search(r'p(\d+)', f).group(1)))
texts = []
pdf_parts = []
tmp = tempfile.mkdtemp()
for i, img in enumerate(pages):
    base = os.path.join(tmp, f"p{i:03d}")
    # texte
    subprocess.run(["tesseract", img, base, "-l", "fra"],
                   stderr=subprocess.DEVNULL, check=False)
    txt = open(base + ".txt", encoding="utf-8", errors="replace").read() if os.path.exists(base+".txt") else ""
    texts.append(f"\n\n----- Page {i+1} -----\n{txt.strip()}")
    # pdf page avec couche texte
    subprocess.run(["tesseract", img, base, "-l", "fra", "pdf"],
                   stderr=subprocess.DEVNULL, check=False)
    if os.path.exists(base + ".pdf"):
        pdf_parts.append(base + ".pdf")
    if (i+1) % 10 == 0:
        print(f"  {i+1}/{len(pages)} pages OCR")

full = "".join(texts)
open("corpus/calameo/Lexique-mortel_Plateforme-VIP.txt", "w", encoding="utf-8").write(full)
print(f"Texte OCR : {len(full)} caractères sur {len(pages)} pages")

# fusionner les PDF page-par-page (avec couche texte)
out = fitz.open()
for p in pdf_parts:
    out.insert_pdf(fitz.open(p))
out.save("corpus/calameo/Lexique-mortel_Plateforme-VIP_OCR.pdf")
out.close()
print(f"PDF OCR fusionné : {len(pdf_parts)} pages -> Lexique-mortel_Plateforme-VIP_OCR.pdf")
print("\n--- aperçu texte ---")
print(full[:800])
