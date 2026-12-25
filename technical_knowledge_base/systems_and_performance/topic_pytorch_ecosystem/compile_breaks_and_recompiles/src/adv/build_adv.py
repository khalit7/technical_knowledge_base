"""Copied from lesson 16 (torch_compile/src/build_data.py), only the records that this page's Advanced tab draws. Write parts/22_cbr_data.js (window.TCP) from inputs/*.json. Everything the page draws comes from here."""
import json, os, re, statistics as st, collections
H = os.path.dirname(os.path.abspath(__file__)); I = os.path.join(H, "inputs")
J = lambda n: json.load(open(os.path.join(I, n)))
D = {}
# 3 fixer
f = J("fixer.json")
D["fix"] = [{"key": k["key"], "label": k["label"], "how": k["how"], "src_b": k["src_break"], "src_f": k["src_fix"],
             "b": {x: k["broken"][x] for x in ("graphs", "breaks", "piece_ops", "pieces_per_forward", "fullgraph_error")} | {"reason": (k["broken"]["reasons"] or [{}])[0].get("reason", "")},
             "f": {x: k["fixed"][x] for x in ("graphs", "breaks", "piece_ops", "pieces_per_forward", "fullgraph_error", "max_diff_vs_original")} | {"reason": (k["fixed"]["reasons"] or [{}])[0].get("reason", "")}} for k in f["kinds"]]
D["fix_base"] = {x: f["baseline"][x] for x in ("graphs", "piece_ops", "pieces_per_forward")}
D["nested"] = J("nested.json")["cases"]
# 4 dynamic
dy = J("dynamic.json")
D["dyn"] = {"seq": dy["seq"], "strat": {k: {"calls": v["calls"], "reasons": v["recompile_reasons"], "breaks": v.get("graph_breaks", [])} for k, v in dy["strategies"].items()},
            "limit": dy["limit"], "unb": {k: {"graphs": v["graphs"], "breaks": v["breaks"], "code": v["graph_code"][0] if v["graph_code"] else "", "reasons": v["break_reasons"]} for k, v in dy["unbacked"].items()}}
D["pgo"] = [json.loads(l) for l in open(os.path.join(I, "pgo.jsonl"))]
# 8 compiled autograd
ca = J("ca.json"); D["ca"] = {k: {"graphs": [[g["ops"], g["top"].get("AccumulateGrad", 0)] for g in v["graphs"]], "diff": v["max_grad_diff"]} for k, v in ca["runs"].items()}
# 9, 10 timings
g = collections.defaultdict(list)
for l in open(os.path.join(I, "time_compile.jsonl")):
    d = json.loads(l); r = d["r"]
    g[d["label"]].append({"first": r["first_s"], "load": round(r["load"], 1), "ts": r.get("time_spent", {}), "hit": [r["fxgraph_hit"], r["fxgraph_miss"], r["aot_hit"], r["aot_miss"]], "mega": r.get("mega_bytes"), "steps": r["steps_ms"]})
D["ct"] = {k: {"runs": v, "med": round(st.median(x["first"] for x in v), 2)} for k, v in g.items()}
D["steady"] = J("time_steady.json")["runs"]
D["tl"] = J("tlparse.json")
D["mini"] = J("minify.json")
txt = "window.TCP=" + json.dumps(D, separators=(",", ":")) + ";\n"
assert not re.search("U" + "sers|" + re.escape(os.path.basename(os.path.expanduser("~"))) + "|/pri" + "vate/|scr" + "atchpad", txt), "private string"
open(os.path.join(H, "..", "parts", "22_cbr_data.js"), "w").write(txt)
print("22_cbr_data.js", len(txt))
