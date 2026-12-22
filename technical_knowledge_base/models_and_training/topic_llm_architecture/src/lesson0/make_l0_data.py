"""make_l0_data.py: the numbers lesson 0's figures draw, from out/*.json -> parts/22_js_l0_data.js. python3 make_l0_data.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); J = lambda f: json.load(open(os.path.join(H, "out", f)))
r, g, p, t = J("robin.json"), J("guest.json"), J("pushes.json"), J("toy.json"); m = r["main"]
head = r["attn_last"]["heads"][0]; two = next(h for h in r["attn_last"]["heads"] if (h["block"], h["head"]) == (8, 4)); assert (head["block"], head["head"]) == (5, 8)
hw = [next(x["weight"] for x in J("heads.json")["heads"][k] if x["thing"] == "bone") for k in ("5.8", "8.4")]   # rounded once, from full precision
D = dict(
    toks=[s if i else "start" for i, s in enumerate(m["pieces"])], ids=m["ids"], embed=[[round(x, 3) for x in v] for v in r["embed"]["first8"].values()],
    top=[[a, round(c, 4)] for a, _, c in m["top"][:5]], logits=r["logits_top"], heads=[[hw[k] if i == 5 else round(x, 3) for i, x in enumerate(h["row"])] for k, h in enumerate((head, two))],
    hide=[["(nothing)", [[a, round(c, 3)] for a, _, c in m["top"][:3]]]] + [[w, [[a, round(c, 3)] for a, _, c in top]] for w, _, top in r["off"]["hide"]],
    att1=round(r["part_len"][0][2], 1), len=[round(x, 1) for x in r["stream_len_last"]], lens=[dict(top=l["top"], rank=l["rank"], p=l["p"]) for l in m["lens"]],
    push={w: dict(parts=[[a, b[0], c] for a, b, c in v["parts"]], s=v["start"], a=v["attention"], f=v["feed_forward"], gap=v["gap"]) for w, v in p.items()},
    robin=dict(plain=[round(d["plain_same"], 3) for d in r["lens_study"]["depths"]], trans=[round(d["trans_same"], 3) for d in r["lens_study"]["depths"]]),
    guest=dict(plain=[round(d["plain_same"], 3) for d in g["lens_study"]["depths"]], trans=[round(d["trans_same"], 3) for d in g["lens_study"]["depths"]]), toy=t)
assert len(D["embed"]) == len(D["toks"]) == 11, (len(D["embed"]), len(D["toks"]))
f = os.path.join(H, "../parts/22_js_l0_data.js")
open(f, "w").write("// Lesson 0's numbers, written by src/lesson0/make_l0_data.py from src/lesson0/out/*.json; do not edit by hand.\nwindow.L0D=" + json.dumps(D, ensure_ascii=False, separators=(",", ":")) + ";\n")
print(D["guest"]["plain"], D["guest"]["trans"], D["hide"], D["len"], sep="\n")
