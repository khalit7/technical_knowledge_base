"""make_l1_data.py: the numbers lesson 1's figures draw, from out/*.json and ../out/*.json -> ../parts/22_js_l1_data.js. Standard library only."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); J = lambda f: json.load(open(os.path.join(H, "out", f))); O = lambda f: json.load(open(os.path.join(H, "../out", f)))
toy, rt, vr, rw, sp = J("toy.json"), J("robin_tok.json"), J("vocab_robin.json"), J("rows.json"), J("split.json")
T = json.load(open(os.path.join(H, "../../../src/data/tokenizer.json"))); M = [tuple(m.split(" ")) if isinstance(m, str) else tuple(m) for m in T["model"]["merges"]]; rank = {m: i + 1 for i, m in enumerate(M)}
bones = [dict(p=t, r=[rank.get((a.replace(" ", "Ġ"), b.replace(" ", "Ġ")), 0) for a, b in zip(t, t[1:])]) for t in rt["words"][" bones"]["trace"]]
assert [min(x for x in s["r"] if x) for s in bones[:-1]] == rt["words"][" bones"]["merges"]
WORDS = ["dog", "bird", "red", "sister", "three", "happy", "sad", "angry", "cake", "hand"]
near = {m: {w: [x[:2] for x in rw[m]["near"][w]["raw"][:6]] for w in WORDS} for m in ("robin", "guest")}
def an(m):
    a = rw[m]["analogy_total"]; return dict(n=a["n"], raw=a["raw"], input=a["raw_is_input"], third=a["raw_is_c"], ban=a["excl_all"], none=a["only_c"], pairs=sum(q["pairs"] for q in rw[m]["analogy"].values()))
CT = J("controls.json")["capitals_cut"]
ol, lt = O("arith_olmo.json"), O("letters.json"); ok = lambda k: sum(r[k] for r in lt["rows"])
D = dict(toy=[dict(n=s["symbols"], w=s["words"], p=s["pairs"]) for s in toy["steps"]], sent=rt["sentence"]["pieces"], ids=rt["sentence"]["ids"], grow=rt["grow"], bones=bones,
         voc=[[r["V"], r["chars_per_token"], r["share"], r["work_blocks"], r["work_scores"], r["work_rel"]] for r in vr["rows"]],
         tests=[["additions, written 12345", round(100 * ol["styles"]["plain"]["acc"]), 100], ["additions, written 12,345", round(100 * ol["styles"]["comma"]["acc"]), 100], ["letters, word as written", ok("word_ok"), len(lt["rows"])], ["letters, word spelled out", ok("spelled_ok"), len(lt["rows"])]],
         near=near, king={m: [x[:2] for x in rw[m]["king"]["raw"][:5]] for m in ("robin", "guest")}, an=dict(robin=an("robin"), guest=an("guest")),
         cut=[["nothing blocked", CT["nothing cut"]["first"]], ["later words cannot read piece 1", CT["later tokens cannot read piece 1"]["first"]], ["piece 2 cannot read piece 1", CT["piece 2 cannot read piece 1"]["first"]]], split={m: dict(s=sp[m]["split"], r=sp[m]["right"]) for m in ("robin", "guest")})
open(os.path.join(H, "../parts/22_js_l1_data.js"), "w").write("// Lesson 1's numbers, written by src/lesson1/make_l1_data.py from src/lesson1/out/*.json and src/out/*.json; do not edit by hand.\nwindow.L1D=" + json.dumps(D, ensure_ascii=False, separators=(",", ":")) + ";\n")
print(json.dumps({k: D[k] for k in ("bones", "tests", "king", "an")}, ensure_ascii=False))
