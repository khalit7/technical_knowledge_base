"""make_l9_data.py: the lesson's figure data and prose numbers from the recorded outputs in out/ (stdlib only; run by build.sh).
  -> ../parts/26_js_l9_data.js (window.L9D) and out/prose.json (the @@key@@ numbers build.sh fills into the Reading tab)."""
import glob, json, os, statistics as st
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, "out")
J = lambda n: json.load(open(os.path.join(O, n))) if os.path.exists(os.path.join(O, n)) else None
toy, guest = J("toy.json"), J("guest_cache.json")
D = dict(toy=toy, guest=guest); P = {}
from decimal import Decimal, ROUND_HALF_UP
hu = lambda v, q: str(Decimal(repr(v)).quantize(Decimal(q), rounding=ROUND_HALF_UP))   # round half up, as written by hand
f2, f3 = (lambda v: hu(v, "0.01")), (lambda v: hu(v, "0.001"))
# wren runs
runs = {}
for p in sorted(glob.glob(os.path.join(O, "runs", "*.json"))):
    r = json.load(open(p)); runs.setdefault(r["variant"], {})[r["seed"]] = r
probe = J("wren_probe.json")
LAB = dict(attn="attention", linear="linear", decay="decay", gate="gate", ssm="Mamba-2-style")
kinds = []
for k in ["attn", "linear", "decay", "gate", "ssm"]:
    if k not in runs or len(runs[k]) < 3: continue
    rs = [runs[k][s] for s in sorted(runs[k])]
    hl = [r["heldout"] for r in rs]
    e = dict(id=k, label=LAB[k], heldout=hl, mean=round(st.mean(hl), 4), lo=min(hl), hi=max(hl), params=rs[0]["params"], train_s=[r["train_s"] for r in rs],
             bone=[r["threw"]["p_bone"] for r in rs], fish=[r["ate"]["p_fish"] for r in rs])
    if probe:
        sp = [probe["runs"][f"{k}_s{s}"]["split"] for s in sorted(runs[k]) if f"{k}_s{s}" in probe["runs"]]
        if sp:
            e.update(new=round(st.mean(x["new"] for x in sp), 4), seen=round(st.mean(x["seen"] for x in sp), 4), share_seen=sp[0]["share_seen"],
                     new_each=[x["new"] for x in sp], seen_each=[x["seen"] for x in sp])
            cp = [probe["runs"][f"{k}_s{s}"]["copy"] for s in sorted(runs[k])]
            e["copy"] = [dict(L=c[0]["L"], acc=[x[i]["acc"] for x in cp], second=[x[i]["second"] for x in cp]) for i, c in enumerate(zip(*cp))]
    kinds.append(e)
    P[f"{k}_mean"] = f3(e["mean"]); P[f"{k}_lo"] = f3(e["lo"]); P[f"{k}_hi"] = f3(e["hi"]); P[f"{k}_params"] = f"{e['params']:,}"
    if "seen" in e:
        P[f"{k}_sub"] = f3(e["share_seen"] * e["seen"] + (1 - e["share_seen"]) * e["new"])   # the 2,000-window subset's overall loss
        P[f"{k}_new"] = f2(e["new"]); P[f"{k}_seen"] = f2(e["seen"]); P[f"{k}_new3"] = f3(e["new"]); P[f"{k}_seen3"] = f3(e["seen"])
        P[f"{k}_new_r"] = f"{f3(min(e['new_each']))} to {f3(max(e['new_each']))}"; P[f"{k}_seen_r"] = f"{f3(min(e['seen_each']))} to {f3(max(e['seen_each']))}"
        P[f"{k}_copy_max"] = f"{100 * max(max(c['acc']) for c in e['copy']):.1f}%"
        for c in e["copy"]:
            P[f"{k}_copy{c['L']}"] = f"{round(100 * st.mean(c['acc']))}%"
            P[f"{k}_copy{c['L']}_lo"] = f"{round(100 * min(c['acc']))}%"; P[f"{k}_copy{c['L']}_hi"] = f"{round(100 * max(c['acc']))}%"
gd = J("gate_dist.json")
if gd:
    g3 = list(gd.values()); rng = lambda f, fmt: f"{fmt(min(f(g) for g in g3))} to {fmt(max(f(g) for g in g3))}"
    pc = lambda v: f"{round(100 * v)}%"
    P["gd_med"] = rng(lambda g: g["quantiles"][2], f2); P["gd_hi"] = rng(lambda g: g["share_above_095"], pc)
    P["gd_lo"] = f"about {round(100 * st.mean(g['share_below_05'] for g in g3))}%"; P["gd_heads"] = rng(lambda g: g["heads_above_095"], str); P["gd_nheads"] = str(g3[0]["heads"])
if kinds:
    D["wren"] = dict(kinds=kinds)
    P["wren_copy_max"] = f"{100 * max(max(max(c['acc']) for c in e['copy']) for e in kinds if 'copy' in e):.1f}%"
    for k in kinds:
        if k["id"] != "attn" and "new" in k:
            a0 = kinds[0]; sh = lambda x: float(f3(x))                       # differences of the numbers as shown (3 decimals), so the page's sums agree
            for nm, v in [("held", sh(k["mean"]) - sh(a0["mean"])), ("new", sh(k["new"]) - sh(a0["new"])), ("seen", sh(k["seen"]) - sh(a0["seen"]))]:
                P[f"{k['id']}_a{nm}"] = f"{abs(v):.3f}"; P[f"{k['id']}_d{nm}"] = f"{v:+.3f}".replace("-", "−")
if probe:
    P["share_seen"] = f"{100 * probe['runs']['attn_s0']['split']['share_seen']:.1f}%" if "attn_s0" in probe["runs"] else "?"
    if "forms" in probe:
        P["forms_diff"] = f"{probe['forms']['max_logit_diff']:.5f}"; P["forms_same"] = str(probe["forms"]["same_text"])
    if "speed" in probe:
        P["sp_par"] = f"{probe['speed']['parallel_s']:.3f}"; P["sp_loop"] = f"{probe['speed']['loop_s']:.2f}"
        P["sp_ratio"] = str(round(probe["speed"]["loop_s"] / probe["speed"]["parallel_s"]))
    gs = [probe["runs"][k]["gates"] for k in probe["runs"] if "gates" in probe["runs"][k]]
    if gs:
        P["g_lmin"] = f2(min(min(g["per_layer_start"]) for g in gs)); P["g_lmax"] = f2(max(max(g["per_layer_start"]) for g in gs))
        P["g_start"] = f2(st.mean(g["at_start"] for g in gs)); P["g_else"] = f2(st.mean(g["elsewhere"] for g in gs))
        P["g_start_each"] = ", ".join(f2(g["at_start"]) for g in gs); P["g_else_each"] = ", ".join(f2(g["elsewhere"] for g in [g]) if False else f2(g["elsewhere"]) for g in gs)
        D["gates"] = gs
    m = probe.get("memory")
    if m: P["wren_cache_tok"] = f"{m['attn_cache_per_token']:,}"; P["wren_state"] = f"{m['fixed_state']:,}"; P["wren_cache_256"] = f"{m['attn_cache_per_token'] * 256:,}"
# Pythia against Mamba
cps = [J("copy_pythia.json"), J("copy_mamba.json")]
if all(cps):
    ms = []
    for c, lab in zip(cps, ["Pythia-160M", "Mamba-130M"]):
        m = c["models"][0]; m["label"] = lab; ms.append(m)
        key = "py" if "pythia" in m["name"] else "ma"
        P[f"{key}_params"] = f"{round(m['params'] / 1e6)} million"
        for x in m["copy"]:
            P[f"{key}_c{x['L']}"] = f"{round(100 * x['acc'])}%"; P[f"{key}_c{x['L']}_loss"] = f2(x["second"]); P[f"{key}_c{x['L']}_first"] = f2(x["first"])
            P[f"{key}_c{x['L']}_lo"] = f"{round(100 * min(x['acc_each']))}%"; P[f"{key}_c{x['L']}_hi"] = f"{round(100 * max(x['acc_each']))}%"
        for x in m["story"]:
            P[f"{key}_s{x['L']}"] = f"{round(100 * x['acc'])}%"; P[f"{key}_s{x['L']}_first"] = f"{round(100 * x['first_acc'])}%"
        for x in m["find"]:
            P[f"{key}_f{x['L']}"] = f"{sum(x['hit_each'])} of {len(x['hit_each'])}"; P[f"{key}_f{x['L']}_p"] = f2(x["p"])
        mem = m["memory"]
        if mem["kind"] == "cache": P["py_cache_tok"] = f"{mem['per_token_numbers']:,}"
        else:
            ssm = mem["layers"] * mem["inner"] * mem["state_size"]; conv = mem["layers"] * mem["inner"] * (mem["conv"] - 1)
            assert ssm + conv == mem["state_numbers"]                          # recurrent state + the convolution's last 3 inputs
            P["ma_state"] = f"{ssm:,}"; P["ma_conv"] = f"{conv:,}"; P["ma_layers"] = str(mem["layers"]); P["ma_inner"] = f"{mem['inner']:,}"; P["ma_n"] = str(mem["state_size"])
            import math; P["ma_bits_tok"] = f"{round(ssm / math.log2(49000), -3):,.0f}"   # random ids drawn from 49,000: log2(49,000) bits each
    if "py_cache_tok" in P and "ma_state" in P:
        P["equal_tok"] = str(round(int(P["ma_state"].replace(",", "")) / int(P["py_cache_tok"].replace(",", ""))))
    D["copy"] = dict(copy_lengths=cps[0]["copy_lengths"], find_lengths=cps[0]["find_lengths"], models=ms)
json.dump(P, open(os.path.join(O, "prose.json"), "w"), indent=1, sort_keys=True)
with open(os.path.join(H, "..", "parts", "26_js_l9_data.js"), "w") as f:
    f.write("// written by src/lesson9/make_l9_data.py from src/lesson9/out/; do not edit by hand\nwindow.L9D=" + json.dumps(D, separators=(",", ":")) + ";\n")
print("prose keys", len(P), "kinds", [k["id"] for k in kinds], "copy", bool(all(cps)))
