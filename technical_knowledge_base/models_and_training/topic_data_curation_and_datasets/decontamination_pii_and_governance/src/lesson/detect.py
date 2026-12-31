"""Lesson 9: what each n-gram rule finds among the copies put into sparrow's data (section 4 and 6).
For every V, P and T copy: scan.py's check of the copy's text against all 15,256 items; the copy's own item's coverage and
longest match; the three rules. Also items too short for a rule. Writes out/detect.json."""
import sys, os, json, statistics
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scan as S, items as I, recipes_l9 as R
v, p, t = R.copies()
own = {x["k"]: i for i, x in enumerate(S.ITEMS) if x["test"] == "arc_easy"}
out = {"groups": {}, "examples": {}}
for grp, src in (("V", v), ("P", p), ("T", t)):
    rows = []
    for k in sorted(src):
        i = own[k]; L = len(S.TOK[i]); res = {j: (g, c, l) for j, g, c, l in S.check(I.norm(src[k]))}
        g, c, l = res.get(i, (0, 0.0, 0))
        rules = {"13-gram": l >= 13, "tulu": c > 0.5, "longest": l >= max(8, L / 2)}
        rows.append(dict(k=k, item_len=L, longest=l, cov=c, rules=rules, other_items=len([j for j in res if j != i])))
    n = len(rows)
    out["groups"][grp] = dict(n=n, longest_median=statistics.median(r["longest"] for r in rows),
                             flag={r: sum(x["rules"][r] for x in rows) for r in ("13-gram", "tulu", "longest")},
                             any=sum(any(x["rules"].values()) for x in rows), rows=rows)
    print(grp, n, out["groups"][grp]["longest_median"], out["groups"][grp]["flag"], out["groups"][grp]["any"])
# an example of P and of T for the figure: the item of median longest match in each group, words marked
for grp, src in (("P", p), ("T", t)):
    rows = sorted(out["groups"][grp]["rows"], key=lambda r: (r["longest"], r["k"]))
    r = rows[len(rows) // 2]; k = r["k"]; it = S.TOK[own[k]]; cp = I.norm(src[k])
    gi = {tuple(it[q:q + 8]) for q in range(len(it) - 7)}; gc = {tuple(cp[q:q + 8]) for q in range(len(cp) - 7)}; sh = gi & gc
    hi = [False] * len(it); hc = [False] * len(cp)
    for q in range(len(it) - 7):
        if tuple(it[q:q + 8]) in sh: hi[q:q + 8] = [True] * 8
    for q in range(len(cp) - 7):
        if tuple(cp[q:q + 8]) in sh: hc[q:q + 8] = [True] * 8
    out["examples"][grp] = dict(k=k, item=it, item_hit=hi, copy=cp, copy_hit=hc, longest=r["longest"], copy_text=src[k], item_text=S.ITEMS[own[k]]["text"])
json.dump(out, open(os.path.expanduser("~/kb_data/data/l9/out/detect.json"), "w"))
