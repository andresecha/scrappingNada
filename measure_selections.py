#!/usr/bin/env python3
"""Resuelve la query de cada selección (SearchMinify) de la página de documentación
de referencia y mide su NBResults. Guarda queries + conteos."""
import json, time, uuid, requests
from playwright.sync_api import sync_playwright

sels = json.load(open("vigipallia_all_selections.json"))
queries = {}
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(user_agent="Mozilla/5.0 Chrome/120")
    pg = ctx.new_page()
    box = {}
    pg.on("request", lambda r: box.__setitem__("last", r.post_data) if ("Search.svc/Search" in r.url and r.post_data) else None)
    for h, label in sels.items():
        box.clear()
        try:
            pg.goto(f"https://vigipallia.parlons-fin-de-vie.fr/Default/SearchMinify/{h}",
                    wait_until="networkidle", timeout=60000)
            time.sleep(2)
        except Exception as e:
            print(h, label[:30], "goto ERR", str(e)[:40])
        if "last" in box:
            try:
                queries[h] = {"label": label, "query": json.loads(box["last"])["query"]}
            except Exception as e:
                print(h, "parse ERR", e)
    b.close()

# contar NBResults
H = {"User-Agent": "Mozilla/5.0 Chrome/120", "Content-Type": "application/json; charset=UTF-8", "X-Requested-With": "XMLHttpRequest"}
S = requests.Session(); S.headers.update(H)
url = "https://vigipallia.parlons-fin-de-vie.fr/Portal/Recherche/Search.svc/Search"
results = []
for h, d in queries.items():
    q = dict(d["query"]); q["Page"] = 0; q["ResultSize"] = 1; q["QueryGuid"] = str(uuid.uuid4())
    try:
        nb = S.post(url, data=json.dumps({"query": q, "sst": 4}), timeout=30).json()["d"]["SearchInfo"]["NBResults"]
    except Exception as e:
        nb = -1
    results.append((nb, d["label"], h))
    d["nbresults"] = nb

json.dump(queries, open("vigipallia_all_queries.json", "w"), ensure_ascii=False, indent=1)
results.sort(reverse=True)
print(f"{'NB':>6}  selección")
for nb, label, h in results:
    print(f"{nb:>6}  {label[:60]}")
print(f"\nTotal selecciones resueltas: {len(queries)}")
