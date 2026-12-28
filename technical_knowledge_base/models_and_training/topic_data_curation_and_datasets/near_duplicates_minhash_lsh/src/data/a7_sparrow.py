"""sparrow on three recipes at fixed compute (160M tokens, 2 seeds each): first_wet (the world's runs), first_wet_nomh
(the same without stage 6, this lesson's runs) and first_wet_agg (stage 6 at 28 x 4, this lesson's runs).
Verdicts as lesson 2, with the course's noise floor (lead, 2026-12-28): difference of means over the pooled spread of the
two recipes' seeds (ddof 1), but never over less than the reference seed spread from FineWeb's three seeds (world runs
fineweb_s0..s2: C4 0.0114, HellaSwag 0.0015, ARC-Easy 0.0041, PIQA 0.0033, SciQ 0.0053); under 3 such spreads is "cannot tell". Writes out/sparrow.json. Reads runs from the world and from this lesson's overlay (DC_WORLD)."""
import json, math, os, statistics as st, sys
from pathlib import Path
WORLD = os.path.expanduser("~/kb_data/data/world/runs"); MINE = os.path.expanduser("~/kb_data/data/l6/w/runs")
OUT = Path(__file__).resolve().parent / "out" / "sparrow.json"
REC = {"first_wet": (WORLD, "first_wet: stage 6 at FineWeb's 14 x 8"), "first_wet_nomh": (MINE, "no stage 6"),
       "first_wet_agg": (MINE, "stage 6 at 28 x 4")}
M = [("bpb_c4_domains", "C4 bits per byte", 4, None, -1), ("hellaswag_acc", "HellaSwag", 3, 0.25, 1),
     ("arc_easy_acc", "ARC-Easy", 3, 0.25, 1), ("piqa_acc", "PIQA", 3, 0.5, 1), ("sciq_acc", "SciQ", 3, 0.25, 1),
     ("bpb_wikipedia", "Wikipedia bits per byte", 4, None, -1), ("bpb_fineweb_edu", "FineWeb-Edu bits per byte", 4, None, -1)]
runs = {}
for rc, (base, _) in REC.items():
    rs = []
    for s in (0, 1):
        f = Path(base) / f"{rc}_s{s}" / "result.json"
        if f.exists(): rs.append(json.load(open(f)))
    runs[rc] = rs
missing = [rc for rc, rs in runs.items() if len(rs) < 2]
if missing:
    print("runs missing for", missing, {k: len(v) for k, v in runs.items()}); sys.exit(1)
fin = lambda rc, m: [r["evals"][-1][m] for r in runs[rc]]
FW = [json.load(open(Path(WORLD) / f"fineweb_s{i}" / "result.json"))["evals"][-1] for i in range(3)]
FLOOR = {m: st.stdev([e[m] for e in FW]) for m, *_ in M}
for m, v in {"bpb_c4_domains": 0.0114, "hellaswag_acc": 0.0015, "arc_easy_acc": 0.0041, "piqa_acc": 0.0033, "sciq_acc": 0.0053}.items():
    assert abs(FLOOR[m] - v) < 0.00006, (m, FLOOR[m], v)


def cmp(a, b):
    out = {}
    for m, lab, dg, ch, good in M:
        va, vb = fin(a, m), fin(b, m); d = st.mean(va) - st.mean(vb)
        sp = math.sqrt((st.stdev(va) ** 2 + st.stdev(vb) ** 2) / 2)
        used = max(sp, FLOOR[m]); g = d / used
        verdict = "cannot tell" if abs(g) < 3 else ("better" if g * good > 0 else "worse")
        out[m] = dict(a=st.mean(va), b=st.mean(vb), va=va, vb=vb, diff=d, sd_pooled=sp, floor=FLOOR[m], sd_used=used, floored=used > sp, gap_sd=g, verdict=verdict)
    return out


res = {"recipes": {rc: dict(label=REC[rc][1], docs=None, recipe_tokens=runs[rc][0]["recipe_tokens"], epochs=runs[rc][0]["epochs"],
                            tokens=runs[rc][0]["tokens"]) for rc in REC},
       "nomh_vs_first_wet": cmp("first_wet_nomh", "first_wet"), "agg_vs_first_wet": cmp("first_wet_agg", "first_wet"),
       "measures": [dict(key=m, label=l, digits=dg, chance=ch, lower_better=good < 0) for m, l, dg, ch, good in M],
       "runs": [dict(recipe=rc, label=REC[rc][1], seed=r["seed"], final={m: r["evals"][-1][m] for m, *_ in M},
                     pc={k: r["evals"][-1][k] for k in r["evals"][-1] if k.endswith("_pc")}) for rc in REC for r in runs[rc]]}
json.dump(res, open(OUT, "w"), indent=1)
for k in ("nomh_vs_first_wet", "agg_vs_first_wet"):
    print(k)
    for m, v in res[k].items(): print(f"  {m:18s} a {v['a']:.4f} b {v['b']:.4f} diff {v['diff']:+.4f} pooled {v['sd_pooled']:.4f} used {v['sd_used']:.4f} gap {v['gap_sd']:+.1f} {v['verdict']}")
print({rc: (v["recipe_tokens"], v["epochs"]) for rc, v in res["recipes"].items()})
