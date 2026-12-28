"""Round 1 and 2 reviews (fix list 1, item 8): relabels the older units whose knowledge is now taught in the Reading tab as core,
marks pure headings and sentence fragments as fat (navigation), and adds "home" to every unit: for a core unit the Reading
section that teaches it; for a depth unit the Advanced part (A1 to A6, the A6 aside, the older extraction units) or the
lab tab whose text holds its key; "fat" for fat units. Run from src/ after old/make_ledger.py and a build:
python3 old/ledger_homes.py"""
import collections, html, json, re
def norm(t): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t))).strip().lower()
# id -> Reading section that now teaches the unit (checked by reading both, 2026-12-28)
CORE = {2: "lr-start", 39: "lr-start", 6: "lr-lid", 7: "lr-lid", 8: "lr-lid", 9: "lr-lid", 31: "lr-lid", 202: "lr-lid",
        12: "lr-thr", 17: "lr-thr", 28: "lr-thr", 206: "lr-thr", 208: "lr-thr", 222: "lr-thr", 223: "lr-thr",
        41: "lr-rule", 51: "lr-rule", 73: "lr-rule", 62: "lr-rule", 116: "lr-rule", 120: "lr-rule", 138: "lr-rule", 139: "lr-rule", 157: "lr-rule",
        212: "lr-rule", 213: "lr-rule", 234: "lr-rule", 42: "lr-gopher", 172: "lr-gopher",
        44: "lr-c4", 46: "lr-c4", 71: "lr-c4", 85: "lr-c4", 86: "lr-c4", 87: "lr-c4", 89: "lr-c4", 160: "lr-c4",
        48: "lr-fw", 49: "lr-fw", 77: "lr-fw", 173: "lr-fw", 248: "lr-fw",
        104: "lr-def", 105: "lr-def", 136: "lr-def", 218: "lr-def", 219: "lr-def"}
FAT = {1, 5, 38, 47, 61, 65, 84, 115, 119, 189, 200, 211}   # headings ("... The problem.") and the fragment "FineWeb's own (Penedo et al."
adv = open("parts/35_tab_adv_a.html").read(); parts = re.split(r"<h2>(A\d)\.", adv)
H = {parts[i]: norm(parts[i + 1]) for i in range(1, len(parts), 2)}
H["A6 aside"] = norm(open("parts/35_tab_adv_b_rd.html").read()); H["Advanced: older extraction units"] = norm(open("parts/35_tab_adv_c_old.html").read())
TAB = {"t-rules": norm(open("parts/36_tab_rules.html").read()), "t-labels": norm(open("parts/37_tab_labels.html").read()), "t-pipe": norm(open("parts/38_tab_pipe.html").read())}
NAME = {"t-rules": "Rule workbench tab", "t-labels": "Label browser tab", "t-pipe": "Pipeline lab tab"}
u = json.load(open("ledger.json")); c = collections.Counter()
for x in u:
    k = x.get("key", "").lower()
    if x["id"] in CORE: x["label"] = "core"
    if x["id"] in FAT: x["label"] = "fat"
    if x["label"] == "fat": x["home"] = "fat"
    elif x["label"] == "core" and x["id"] in CORE: x["home"] = "Reading " + CORE[x["id"]] + " (older text kept in " + ("Advanced" if x["tab"] == "t-adv" else NAME[x["tab"]]) + ")"
    else:
        hit = next((g for g, t in list(H.items()) + list(TAB.items()) if k and k in t), None)
        x["home"] = NAME.get(hit, hit) if hit else "Advanced" if x["tab"] == "t-adv" else NAME[x["tab"]]
        if x["label"] == "core": x["home"] = "Reading (older text in " + x["home"] + ")"
    c[x["label"]] += 1
json.dump(u, open("ledger.json", "w"), indent=1, ensure_ascii=False); open("ledger.json", "a").write("\n")
print(dict(c)); print(collections.Counter(x["home"].split(" (")[0] for x in u))
