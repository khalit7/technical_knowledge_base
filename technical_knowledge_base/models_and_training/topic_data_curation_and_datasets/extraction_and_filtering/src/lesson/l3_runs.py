"""Results of the lesson's six runs (three recipes x seeds 0 and 1), pooled spreads and verdicts. Reads
~/kb_data/data/l3/shadow_train/runs/l3_*_s*/result.json; writes out/l3_runs.json (runs, means, verdicts, facts for the page).
Pooled spread of two recipes with two seeds each: sqrt(sum of the 4 squared deviations from each recipe's own mean / 2).
Verdict: |difference of means| / pooled spread >= 3 is better/worse, else "cannot tell"."""
import json, math, os, statistics
H = os.path.expanduser("~/kb_data/data/l3/shadow_train/runs")
R = {"l3_wet": "wet", "l3_traf": "traf", "l3_resi": "resi", "l3_traf_cut": "cut"}
M = {"c4": ("bpb_c4_domains", -1), "hs": ("hellaswag_acc", 1), "arc": ("arc_easy_acc", 1), "piqa": ("piqa_acc", 1), "sciq": ("sciq_acc", 1), "hs_p": ("hellaswag_pc", 1), "arc_p": ("arc_easy_pc", 1), "piqa_p": ("piqa_pc", 1), "sciq_p": ("sciq_pc", 1),
     "wiki": ("bpb_wikipedia", -1), "edu": ("bpb_fineweb_edu", -1)}
FW = [json.load(open(os.path.expanduser(f"~/kb_data/data/world/runs/fineweb_s{i}/result.json")))["final"] for i in range(3)]
FLOOR = {m: statistics.stdev([r[v[0]] for r in FW]) for m, v in M.items()}
runs, epochs, rtok = {}, {}, {}
for r in R:
    runs[r] = []
    for s in (0, 1):
        f = f"{H}/{r}_s{s}/result.json"
        if not os.path.exists(f): continue
        d = json.load(open(f)); fin = d["final"]
        runs[r].append({"seed": s, **{k: fin[v[0]] for k, v in M.items()}, "train_s": d["train_seconds"]}); epochs[r] = d["epochs"]; rtok[r] = d["recipe_tokens"]
mean = lambda xs: sum(xs) / len(xs)
F, ver = {}, {}
for r, k in R.items():
    for m in M:
        xs = [x[m] for x in runs[r]]
        if xs: F[f"a_{m}_{k}"] = f"{mean(xs):.4f}" if m in ("c4", "wiki", "edu") else f"{mean(xs):.4f}"
def verdict(a, b, m):
    xa, xb = [x[m] for x in runs[a]], [x[m] for x in runs[b]]
    if len(xa) < 2 or len(xb) < 2: return None
    ma, mb = mean(xa), mean(xb)
    ss = sum((x - ma) ** 2 for x in xa) + sum((x - mb) ** 2 for x in xb)
    pooled = math.sqrt(ss / (len(xa) + len(xb) - 2)); sp = max(pooled, FLOOR[m])
    z = M[m][1] * (ma - mb) / sp
    word = "better" if z >= 3 else "worse" if z <= -3 else "cannot tell"
    return {"diff": ma - mb, "pooled": pooled, "floor": FLOOR[m], "spread": sp, "floored": sp > pooled, "z": z, "word": word}
pairs = {"tw": ("l3_traf", "l3_wet"), "rw": ("l3_resi", "l3_wet"), "tr": ("l3_traf", "l3_resi"), "cw": ("l3_traf_cut", "l3_wet"), "tc": ("l3_traf", "l3_traf_cut")}
for p, (a, b) in pairs.items():
    for m in M:
        v = verdict(a, b, m)
        if v:
            z = v["z"]; zf = f"{z:+.2f}" if 2.95 <= abs(z) < 3.05 else f"{z:+.1f}"
            sf = f"{v['spread']:.4f}" if v["spread"] >= 0.001 else f"{v['spread']:.5f}"
            F[f"w_{p}_{m}"] = v["word"]; ver[f"{p}_{m}"] = v; F[f"v_{p}_{m}"] = f'{v["word"]} ({zf}; {sf}{"*" if v["floored"] else ""})'
            F[f"z_{p}_{m}"] = zf.lstrip("+-")
for r, k in R.items():
    for x in runs[r]: F[f"c4_{k}_s{x['seed']}"] = f"{x['c4']:.4f}"
    if r in epochs: F[f"ep_{k}"] = f"{epochs[r]:.1f}"
F["fw_c4"] = f"{statistics.mean(r['bpb_c4_domains'] for r in FW):.4f}"
for m in M: F[f"fl_{m}"] = f"{FLOOR[m]:.4f}" if FLOOR[m] >= 0.001 else f"{FLOOR[m]:.5f}"
for p in ("cw", "tc"):
    for m in M:
        F.setdefault(f"v_{p}_{m}", "pending"); F.setdefault(f"z_{p}_{m}", "pending")
for m in M: F.setdefault(f"a_{m}_cut", "pending")
F.setdefault("ep_cut", "pending")
if "cw_c4" in ver:
    mc = {r: mean([x["c4"] for x in runs[r]]) for r in ("l3_wet", "l3_traf", "l3_traf_cut")}
    gain = mc["l3_wet"] - mc["l3_traf"]; text = mc["l3_wet"] - mc["l3_traf_cut"]
    F["sh_gain"] = f"{gain:.4f}"; F["sh_text_d"] = f"{text:.4f}"; F["sh_rep_d"] = f"{round(gain, 4) - round(text, 4):.4f}"
    F["sh_text"] = f"{100 * text / gain:.0f}%"; F["sh_rep"] = f"{100 * (gain - text) / gain:.0f}%"
    s0 = [x["c4"] for x in runs["l3_traf_cut"]]
    F["sh_text_s0"] = f"{100 * (mc['l3_wet'] - s0[0]) / gain:.0f}%"
    F["x_cut_reading"] = "see the plain-words reading above."
else:
    F["x_cut_reading"] = "pending, its two runs are queued."
    F["x_cut_summary"] = "The repetition control (trafilatura's text cut to WET's size, read as often) is pending: its two runs are queued."
out = {"floor": FLOOR, "runs": runs, "epochs": epochs, "recipe_tokens": rtok, "verdicts": ver, "facts": F}
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "l3_runs.json"), "w"), indent=1)
print(json.dumps(F, indent=0))
