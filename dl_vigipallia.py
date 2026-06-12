#!/usr/bin/env python3
"""Télécharge les documents primaires des notices VigiPallia + extrait le texte."""
import requests, json, os, re, time
import fitz
from bs4 import BeautifulSoup
from urllib.parse import urlparse

H = {"User-Agent":"Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
     "Accept":"text/html,application/xhtml+xml,application/pdf,*/*;q=0.8",
     "Accept-Language":"fr-FR,fr;q=0.9"}
S = requests.Session(); S.headers.update(H)

cat = json.load(open("corpus/vigipallia/_catalogue.json"))
os.makedirs("corpus/vigipallia/pdf", exist_ok=True)
os.makedirs("corpus/vigipallia/txt", exist_ok=True)

# url -> notice (première qui la référence)
url2notice = {}
for c in cat:
    for l in c.get("primary_docs") or []:
        url2notice.setdefault(l, c)

def slug(s, n=70):
    s = re.sub(r'[^\w\-]+', '-', (s or "doc")).strip('-')
    return s[:n] or "doc"

dl = json.load(open("corpus/vigipallia/_dl_state.json")) if os.path.exists("corpus/vigipallia/_dl_state.json") else {}
log = open("corpus/vigipallia/_dl.log", "a")
def L(*a):
    m = " ".join(str(x) for x in a); print(m); log.write(m+"\n"); log.flush()

ok_pdf=ok_html=fail=skip=0
for i,(url,c) in enumerate(sorted(url2notice.items())):
    if url in dl:  # déjà traité
        continue
    name = f"{c['rscid']}_{slug(c['titre'])}"
    try:
        r = S.get(url, timeout=45, allow_redirects=True)
    except Exception as e:
        L(f"[{i}] FAIL net {url} :: {e}"); dl[url]={"status":"neterr"}; fail+=1; continue
    ct = r.headers.get("content-type","").lower()
    body = r.content
    if body[:4] == b"%PDF" or "application/pdf" in ct:
        pp = f"corpus/vigipallia/pdf/{name}.pdf"
        open(pp,"wb").write(body)
        try:
            d=fitz.open(pp); t="\n".join(p.get_text() for p in d); npage=d.page_count; d.close()
        except Exception: t=""; npage=0
        open(f"corpus/vigipallia/txt/{name}.txt","w",encoding="utf-8").write(t)
        dl[url]={"status":"pdf","file":name+".pdf","pages":npage,"chars":len(t)}
        ok_pdf+=1; L(f"[{i}] PDF  {npage}p {len(t)}c  {name[:50]}")
    elif "html" in ct and r.status_code==200:
        s=BeautifulSoup(r.text,"html.parser")
        for tag in s(["script","style","nav","footer","header"]): tag.decompose()
        main=s.find("main") or s.find("article") or s.body or s
        t=re.sub(r'\n{3,}','\n\n', main.get_text("\n",strip=True))
        # ignorer pages quasi vides / challenge JS
        if len(t)<400 or "enable JavaScript" in t:
            dl[url]={"status":"html-empty","chars":len(t)}; skip+=1; L(f"[{i}] skip html-empty {name[:50]}")
        else:
            open(f"corpus/vigipallia/txt/{name}_PAGE.txt","w",encoding="utf-8").write(t)
            dl[url]={"status":"html","file":name+"_PAGE.txt","chars":len(t)}
            ok_html+=1; L(f"[{i}] HTML {len(t)}c  {name[:50]}")
    else:
        dl[url]={"status":f"other-{r.status_code}-{ct[:20]}"}; skip+=1; L(f"[{i}] skip {r.status_code} {ct[:20]} {name[:50]}")
    json.dump(dl, open("corpus/vigipallia/_dl_state.json","w"), ensure_ascii=False)
    time.sleep(0.4)

L(f"\n=== FINI: {ok_pdf} PDF, {ok_html} pages HTML, {skip} ignorés, {fail} échecs ===")

# Compiler les résumés (Desc) des notices par sélection -> corpus texte
from collections import defaultdict
bysel=defaultdict(list)
for c in cat: bysel[c["selection"]].append(c)
for sel,items in bysel.items():
    lines=[]
    for c in items:
        lines.append(f"### {c['titre']}\nType: {c['type']} | Date: {c['date']} | Auteur: {c['auteur']}\nURL: {c['notice_url']}\n\n{c['resume'] or ''}\n\n---\n")
    open(f"corpus/vigipallia/txt/_NOTICES_{sel}.txt","w",encoding="utf-8").write("\n".join(lines))
L("Résumés de notices compilés par sélection.")
log.close()
