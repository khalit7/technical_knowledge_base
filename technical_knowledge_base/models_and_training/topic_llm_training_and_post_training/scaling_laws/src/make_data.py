"""make_data.py: writes parts/22_js_sl_0data.js (window.SLD) from out/ (fit.json, sweep/*.json, downstream.json,
kaplan.json). Run by build.sh; stdlib only."""
import glob, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
fit = json.load(open(os.path.join(HERE, "out/fit.json")))
runs = []
for f in sorted(glob.glob(os.path.join(HERE, "out/sweep/*.json"))):
    r = json.load(open(f))
    rows = r["rows"]
    step = max(1, len(rows) // 60)
    curve = [[row[0] * 16384, row[1]] for row in rows[::step]]
    if curve[-1][0] != rows[-1][0] * 16384:
        curve.append([rows[-1][0] * 16384, rows[-1][1]])
    runs.append({"name": r["name"], "size": r["size"], "N": r["params"], "Nne": r["params_non_embedding"],
                 "Ct": r["budget_target"], "C": r["flops_6ND"], "D": r["tokens"], "steps": r["steps"],
                 "warmup": r["warmup"], "lr": r["peak_lr"], "epochs": round(r["epochs"], 3), "loss": r["heldout_loss"],
                 "s": r["train_s"], "curve": curve})
d = {"runs": runs}
for k in ("isoflop", "frontier", "frontier_non_embedding", "law", "robin_base", "leave_one_budget_out", "overtrain"):
    d[k] = fit[k]
d["law"] = {k: v for k, v in d["law"].items() if k != "residuals"} | {"residuals": fit["law"]["residuals"]}
for name in ("downstream", "kaplan"):
    p = os.path.join(HERE, "out", name + ".json")
    d[name] = json.load(open(p)) if os.path.exists(p) else None


def rnd(x):
    if isinstance(x, float):
        return float(f"{x:.6g}")
    if isinstance(x, list):
        return [rnd(v) for v in x]
    if isinstance(x, dict):
        return {k: rnd(v) for k, v in x.items()}
    return x


with open(os.path.join(HERE, "parts/22_js_sl_0data.js"), "w") as f:
    f.write("// written by src/make_data.py from src/out/; do not edit by hand\nwindow.SLD=" +
            json.dumps(rnd(d), separators=(",", ":"), sort_keys=True) + ";\n")


# ---- the Advanced tab's A1 to A3b, from adv_a.tpl.html (numbers straight from out/)
def g(x, n=3):
    return f"{x:.{n}g}"


def sci(x):
    e = int(f"{x:e}".split("e")[1]); m = x / 10 ** e
    return (f"{m:.2g} × " if abs(m - 1) > 0.01 else "") + f"10<sup>{e}</sup>"


def r3(x):
    from decimal import Decimal, ROUND_HALF_UP
    return str(Decimal(str(x)).quantize(Decimal('0.001'), ROUND_HALF_UP))


def runlab(k):
    m = re.match(r"^(\w+?)_(\d)e(\d+)$", k)
    return f"{m.group(1)} at {sci(int(m.group(2)) * 10 ** int(m.group(3)))}" if m else k


def big(x):
    return f"{x / 1e9:.2f}B" if x >= 1e9 else f"{x / 1e6:.1f}M" if x >= 1e6 else f"{x:,.0f}"


TEXT = json.load(open(os.path.join(HERE, "adv_text.json"))) if os.path.exists(os.path.join(HERE, "adv_text.json")) else {}
tpl = open(os.path.join(HERE, "adv_a.tpl.html")).read()
res = fit["law"]["residuals"]
order = sorted(runs, key=lambda r: (r["Ct"], r["N"]))
rows = "".join(f"<tr><td>{r['size']} at {sci(r['Ct'])}</td><td>{r['N']:,}</td><td>{r['D']:,}</td><td>{r['C']:.2e}</td><td>{r['D'] / r['N']:.1f}</td>"
               f"<td>{r['steps']:,}</td><td>{r['warmup']}</td><td>{r['epochs']:.2f}</td><td>{r['loss']:.3f}</td><td>{res[r['name']]:+.3f}</td><td>{r['s']:.0f}</td></tr>\n"
               for r in order)
iso = "".join(f"<tr><td>{sci(q['C'])}</td><td>{', '.join(q['sizes'])}</td><td>{q['coef'][0]:.3f}, {q['coef'][1]:.3f}, {q['coef'][2]:.2f}</td><td>{big(q['N_opt'])}</td>"
              f"<td>{big(q['D_opt'])}</td><td>{q['tokens_per_param']:.1f}</td><td>{q['L_min']:.3f}</td><td>{q['best_run'].split('_')[0]}</td></tr>\n" for q in fit["isoflop"])
fne = fit["frontier_non_embedding"]
nerows = "; ".join(f"{sci(q['C'])}: {big(q['N_opt'])}" for q in fne["isoflop"])
loo = "".join(f"<tr><td>{sci(q['left_out'])}</td><td>{q['alpha']:.3f}</td><td>{q['beta']:.3f}</td><td>{q['E']:.3f}</td><td>{q['max_abs_error']:.3f}</td><td>{q['robin_base_pred']:.3f}</td></tr>\n"
              for q in fit["leave_one_budget_out"])
kap = d["kaplan"] or []
kaprows = "".join(f"<tr><td>{runlab(k['run'])}</td><td>{k['tokens']:,}</td><td>{k['own_schedule_512']:.3f}</td><td>{k['robin_base_log_512']:.3f}</td><td>{k['gap']:+.3f}</td></tr>\n" for k in kap)
ds = d["downstream"] or {}
dsrows = "".join(f"<tr><td>{runlab(k)}</td><td>{({r['size']: r['N'] for r in runs} | {'robin': 27435520}).get(v['size'], 0):,}</td><td>{v['base_heldout_loss']:.3f}</td><td>{v['base_words']['all_three']:.3f}</td>"
                 f"<td>{v['sft_words']['word_use']:.3f}</td><td>{r3(v['sft_words']['all_three'])}</td><td>{v['sft_words']['answer_tokens']:.0f}</td><td>{v['sft_heldout_loss']:.3f}</td></tr>\n"
                 for k, v in sorted(ds.items(), key=lambda kv: -kv[1]["base_heldout_loss"]))
p = fit["law"]
rep = {"SWEEP_ROWS": rows, "TOTAL_MIN": f"{sum(r['s'] for r in runs) / 60:.0f}", "ISO_ROWS": iso,
       "A": f"{fit['frontier']['a']:.3f}", "K": f"{fit['frontier']['k']:.3g}", "ANE": f"{fne['a']:.3f}", "NEROWS": nerows,
       "E": f"{p['E']:.3f}", "AA": f"{p['A']:.4g}", "AL": f"{p['alpha']:.3f}", "BB": f"{p['B']:.4g}", "BE": f"{p['beta']:.3f}",
       "RMS": f"{p['rms_residual']:.3f}", "LOO_ROWS": loo, "KAP_ROWS": kaprows, "DS_ROWS": dsrows}
rep |= TEXT
for k, v in rep.items():
    tpl = tpl.replace("@@" + k + "@@", v)
left = [m for m in __import__("re").findall(r"@@(\w+)@@", tpl)]
if left:
    print("make_data: placeholders left in the Advanced tab:", left)
open(os.path.join(HERE, "parts/30_tab_adv_a.html"), "w").write(tpl)
