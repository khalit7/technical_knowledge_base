"""Adds "home" to every ledger unit (lesson 3 rebuild): A1, A2 (lesson 4) or A3 (lesson 10) when its key is in that Advanced part,
else the tab it was on; fat units get "fat". Prints the counts. Run from src/: python3 lesson/ledger_homes.py"""
import collections, html, json, re
def norm(t): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t))).strip().lower()
G = {"A3": norm(open("parts/30_tab_adv_d.html").read()), "A2": norm(open("parts/30_tab_adv_c.html").read()), "A1": norm(open("parts/30_tab_adv_b.html").read())}
u = json.load(open("ledger.json")); c = collections.Counter()
for x in u:
    k = x.get("key", "").lower()
    x["home"] = "fat" if x["label"] == "fat" else next((g for g, t in G.items() if k and k in t), x["tab"])
    c[x["home"]] += 1
json.dump(u, open("ledger.json", "w"), indent=1, ensure_ascii=False); open("ledger.json", "a").write("\n")
print(dict(c))
