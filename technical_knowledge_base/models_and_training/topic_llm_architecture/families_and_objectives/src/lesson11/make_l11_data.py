"""make_l11_data.py: every number the Reading tab prints, from out/ -> out/prose.json (the @@key@@ fills, build.sh) and
../parts/22_js_l11_data.js (window.L11D, the figures). Run by build.sh; standard library only; do not edit the outputs by hand.
Rounding: decimal, half up. Means are over the three runs of each kind; spreads are largest minus smallest. It also asserts the
claims the prose makes, so a rerun that changes them stops the build."""
import json, glob, os, statistics as S
from decimal import Decimal, ROUND_HALF_UP
H = os.path.dirname(os.path.abspath(__file__))
def r(x, n=3): return str(Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-n), rounding=ROUND_HALF_UP))
def pc(x, n=0): return r(100 * x, n) + "%"
def th(x): return f"{int(x):,}"
def runs(kind):
    out = {}
    for f in sorted(glob.glob(os.path.join(H, "out", kind, "*.json"))):
        d = json.load(open(f)); out.setdefault(d["variant"] + ("_both" if d.get("reads_both_ways") and d["variant"] not in ("mlm",) and kind == "probe" else ""), []).append(d)
    return out
R, J, PR = runs("runs"), runs("judge"), runs("probe")
for v in ("clm", "leak", "mlm", "prefix", "t5", "mtp", "clm_eq", "t5_x4", "mlm_x4", "clm_x4", "t5_lr0.001", "t5_lr0.0003"): assert len(R.get(v, [])) == 3, ("runs", v)
for v in ("clm", "leak", "mlm", "prefix", "t5", "mtp", "clm_eq", "t5_x4", "mlm_x4", "clm_x4"): assert len(J.get(v, [])) == 3, ("judge", v)
m = lambda xs: S.mean(xs); lo = lambda xs: min(xs); hi = lambda xs: max(xs)
def jv(v, k): return [d[k] for d in J[v]]
def rv(v, k): return [d[k] for d in R[v]]
P = {}
toy = json.load(open(os.path.join(H, "out/toy.json")))
P["x_w0"], P["x_w1"] = (r(w) for w in toy["cross"]["weights"]); P["x_o0"], P["x_o1"] = (r(x) for x in toy["cross"]["brings_back"])
P["uniform"] = "8.318"; P["steps"] = th(R["clm"][0]["steps"])
# section 1
P["clm_loss"] = r(m(rv("clm", "heldout_all"))); P["clm_lo"], P["clm_hi"] = r(lo(rv("clm", "heldout_all"))), r(hi(rv("clm", "heldout_all")))
P["sp_clm"] = "at most " + r(hi(rv("clm", "heldout_all")) - lo(rv("clm", "heldout_all")), 3)
lt = [d["rows"][-1][1] for d in R["leak"]]; l250 = [d["rows"][0][1] for d in R["leak"]]
P["leak_train"] = r(m(lt)); P["leak_train250"] = r(m(l250), 2)
P["leak_causal"] = r(m(rv("leak", "heldout_all")), 1); P["leak_lo"], P["leak_hi"] = r(lo(rv("leak", "heldout_all")), 2), r(hi(rv("leak", "heldout_all")), 2)
assert lo(rv("leak", "heldout_all")) > 8.318 and max(lt) < 0.1
# section 2
P["tpt_mlm"] = r(m(rv("mlm", "targets_per_text")), 1); P["tpt_prefix"] = r(m(rv("prefix", "targets_per_text")), 0)
for v in ("mlm", "clm", "prefix", "t5"):
    b = jv(v, "blank_top1"); P[f"{v}_blank"] = pc(m(b)); P[f"{v}_blank_lo"], P[f"{v}_blank_hi"] = pc(lo(b)), pc(hi(b))
for v in ("mlm", "clm", "t5"): P[f"{v}_writer"] = pc(m(jv(v, "writer_top1")))
P["mlmx4_blank"] = pc(m(jv("mlm_x4", "blank_top1")))
for v in ("mlm_x4", "clm_x4"): P[v.replace("_x4", "x4") + "_writer"] = pc(m(jv(v, "writer_top1")))
P["clmx4_blank"] = pc(m(jv("clm_x4", "blank_top1")))
assert m(jv("mlm_x4", "blank_top1")) > m(jv("clm_x4", "blank_top1")) and m(jv("mlm_x4", "writer_top1")) < m(jv("clm_x4", "writer_top1"))
P["k_resc"] = "32"; P["clm_resc"] = pc(m(jv("clm", "blank_rescore_top1"))); P["clm_in32"] = pc(m(jv("clm", "blank_rescore_in_top32")))
P["clm_left512"] = pc(m(jv("clm", "blank_left_top1_first512")))
assert m(jv("mlm", "blank_top1")) > m(jv("clm", "blank_top1")) + 0.05 and m(jv("clm", "writer_top1")) > m(jv("mlm", "writer_top1")) + 0.1
assert m(jv("clm", "blank_rescore_top1")) > m(jv("mlm", "blank_top1"))
mlm_rows = [d["rows"] for d in R["mlm"]]
st = lambda step: [dict(rows)[step] for rows in mlm_rows]
P["mlm500"] = r(m(st(500)), 1); P["mlm750"] = r(min(st(750)), 2) + " to " + r(max(st(750)), 2)
P["mlm_flat"] = th(max(st for st, _ in mlm_rows[0] if all(dict(rr)[st] >= 4.9 for rr in mlm_rows)))
P["mlm_plateau"] = r(m([rows[0][1] for rows in mlm_rows]), 1)
# section 3
for v in ("prefix", "clm"):
    x = jv(v, "second_half"); P[f"{v}_sh"] = r(m(x)); P[f"{v}_sh_lo"], P[f"{v}_sh_hi"] = r(lo(x)), r(hi(x))
assert lo(jv("prefix", "second_half")) > hi(jv("clm", "second_half"))
# section 4, 5
P["p_t5"] = th(R["t5"][0]["params"])
P["t5_end"] = r(m([d["rows"][-1][1] for d in R["t5"]]), 1); P["mlm_end"] = r(m([d["rows"][-1][1] for d in R["mlm"]]), 1)
lr_end = [d["rows"][-1][1] for v in ("t5_lr0.001", "t5_lr0.0003") for d in R[v]]; assert len(lr_end) == 6 and min(lr_end) > 3.0
P["t5lr_lo"], P["t5lr_hi"] = r(min(lr_end), 2), r(max(lr_end), 2)
x4 = sorted(R["t5_x4"], key=lambda d: d["rows"][-1][1]); ok, fail = x4[0], x4[1:]
assert ok["rows"][-1][1] < 2.0 and all(d["rows"][-1][1] > 2.8 for d in fail)
P["t5x4_ok_end"] = r(ok["rows"][-1][1], 2); P["t5x4_fail_end"] = " and ".join(r(d["rows"][-1][1], 2) for d in sorted(fail, key=lambda d: d["rows"][-1][1]))
P["t5_late"] = th(round(next(st for st, l in ok["rows"] if l < 3.0) * 64 * 256 / 1e6, -1))
jx = {d["seed"]: d for d in J["t5_x4"]}; own_ok = jx[ok["seed"]]["own_first_top1"]; own_fail = [jx[d["seed"]]["own_first_top1"] for d in fail]
assert own_ok > max(own_fail) + 0.15
P["t5_own_ok"] = pc(own_ok); P["t5_own_fail"] = " and ".join(pc(x) for x in sorted(own_fail))
P["t5_own50"] = pc(m(jv("t5", "own_first_top1"))); assert m(jv("t5", "own_first_top1")) < 0.1
sc = json.load(open(os.path.join(H, "out/story_check.json")))           # story_check.py
P["sc_first64_fill"], P["sc_all_fill"] = pc(sc["first64_fill"]), pc(sc["all_fill"]); assert abs(sc["first64_fill"] - sc["first64_cont"]) < 0.01 and sc["first64_fill"] - sc["all_fill"] > 0.04
fh = json.load(open(os.path.join(H, "out/first_hole.json")))            # first_hole.py
P["fh_mean"] = r(fh["mean"], 0) + " tokens"; P["fh_64"] = pc(fh["share_64_or_more"], 1)
lay = json.load(open(os.path.join(H, "out/t5_layout/t5_layout.json")))          # t5_layout.py: the hole where the first hole sat in training
P["t5_17"] = pc(m([lay[f"t5_s{k}"] for k in range(3)])); P["t5x4_ok_17"] = pc(lay[f"t5_x4_s{ok['seed']}"])
P["t5x4_fail_17"] = " and ".join(pc(lay[f"t5_x4_s{d['seed']}"]) for d in sorted(fail, key=lambda d: lay[f"t5_x4_s{d['seed']}"]))
P["t5x4_ok_mid"] = pc(jx[ok["seed"]]["blank_top1"])
assert lay[f"t5_x4_s{ok['seed']}"] > 3 * jx[ok["seed"]]["blank_top1"] and max(lay[f"t5_s{k}"] for k in range(3)) < 0.1
# section 6
mt, cl, ce = rv("mtp", "heldout_all"), rv("clm", "heldout_all"), rv("clm_eq", "heldout_all")
P["mtp_loss"] = r(m(mt)); P["mtp_lo"], P["mtp_hi"] = r(lo(mt)), r(hi(mt)); P["mtp_d"] = r(abs(m(mt) - m(cl)), 3)
P["mtp_sp"] = "up to " + r(max(hi(mt) - lo(mt), hi(cl) - lo(cl)), 3); assert abs(m(mt) - m(cl)) < max(hi(mt) - lo(mt), hi(cl) - lo(cl))
f = R["mtp"][0]["mtp_factor"]; P["mtp_factor"] = r(f, 2); P["mtp_pct"] = pc(f - 1)
D_, V_, T_ = 256, 4160, 256                                  # wren's width, vocabulary rows, context (train_wren.flops_per_token)
blk, head, att = 12 * D_ * D_, D_ * V_, 2 * 2 * (T_ / 2) * D_; base = 2 * (6 * blk + head) + 6 * att
parts = [(2 * blk + att) / base, 2 * 2 * D_ * D_ / base, 2 * head / base]; assert abs(1 + sum(parts) - f) < 1e-3
P["mtp_blk"], P["mtp_M"], P["mtp_head"] = (pc(x) for x in parts)
fb = (2 * 6 * blk + 6 * att) / base; P["flop_blocks"], P["flop_head"] = pc(fb), pc(2 * head / base); assert 0.8 < fb < 0.86
P["clmeq_tok"] = r(R["clm_eq"][0]["tokens"] / 1e6, 1); P["clmeq_loss"] = r(m(ce)); P["clmeq_lo"], P["clmeq_hi"] = r(lo(ce)), r(hi(ce)); assert hi(ce) < lo(mt)
P["mtp_agree"] = pc(m(jv("mtp", "mtp_agree"))); P["mtp_t2"] = pc(m(jv("mtp", "mtp_t2_top1"))); P["mtp_main1"] = pc(m(jv("mtp", "main_top1")))
P["p_mtp"] = th(R["mtp"][0]["params"] - R["clm"][0]["params"])
# section 7: probes
probe = {}
for v in ("clm", "mlm", "random"):
    if v in PR:
        probe[v] = {k: [S.mean(d[k]["acc"][L] for d in PR[v]) for L in range(7)] for k in ("current", "next", "previous", "position")}
        probe[v + "_spread"] = max(max(d[k]["acc"][L] for d in PR[v]) - min(d[k]["acc"][L] for d in PR[v]) for k in ("current", "next", "previous", "position") for L in range(7))
for v in ("clm", "mlm", "random"):
    if v in probe:
        for k in ("current", "next", "previous", "position"):
            for L in range(7): P[f"pr_{v}_{k}{L}"] = pc(probe[v][k][L])
un = json.load(open(os.path.join(H, "out/probe_unseen.json")))["unseen_share"]       # probe_unseen.py
P["unseen"] = pc(un); assert 0.9 < (1 - un) / probe["clm"]["current"][0] < 1.01
pr = lambda v, k: probe[v][k]
assert all(pr(v, "current")[6] > 0.9 for v in ("clm", "mlm", "random"))                                 # every stream keeps its own token
assert all(a > b for a, b in zip(pr("clm", "current"), pr("clm", "current")[1:]))                    # the causal wren loses a little at every block
assert all(a < b for a, b in zip(pr("clm", "next"), pr("clm", "next")[1:]))                          # its next token readable more at every block
assert pr("clm", "position")[1] < 0.3 and pr("mlm", "position")[1] < 0.4 and min(pr("random", "position")) > 0.99
spn = lambda v, k: max(max(d[k]["acc"][L] for d in PR[v]) - min(d[k]["acc"][L] for d in PR[v]) for L in range(7))
P["pr_clm_prev_sp"] = r(100 * spn("clm", "previous"), 0); P["pr_clm_next_sp"] = r(100 * spn("clm", "next"), 1)
P["pr_clm_curdrop"] = r(100 * (pr("clm", "current")[0] - pr("clm", "current")[6]), 1)
assert pr("clm", "next")[6] - pr("clm", "next")[0] > 5 * spn("clm", "next")
P["pr_other_sp"] = r(100 * max(spn(v, k) for v in ("clm", "mlm", "random") for k in ("current", "next", "previous", "position") if (v, k) != ("clm", "previous")), 1)
# figures
fig = dict(
    toy=toy,
    leak=dict(train=[d["rows"] for d in R["leak"]], clm_train=[d["rows"] for d in R["clm"]], causal=rv("leak", "heldout_all"), clm=cl, uniform=8.318, unigram=6.005),
    fill=dict(clm=jv("clm", "blank_top1"), mlm=jv("mlm", "blank_top1"), resc=jv("clm", "blank_rescore_top1"), wclm=jv("clm", "writer_top1"), wmlm=jv("mlm", "writer_top1")),
    prefix=dict(prefix=jv("prefix", "second_half"), clm=jv("clm", "second_half")),
    t5=dict(ok=ok["seed"], rows50=[d["rows"] for d in R["t5"]], rows200=[d["rows"] for d in R["t5_x4"]], mlm200=[d["rows"] for d in R["mlm_x4"]]),
    mtp=dict(clm=cl, mtp=mt, clm_eq=ce, agree=jv("mtp", "mtp_agree"), factor=f),
    probe=probe)
json.dump(P, open(os.path.join(H, "out/prose.json"), "w"), indent=1, sort_keys=True)
open(os.path.join(H, "../parts/22_js_l11_data.js"), "w").write("// written by src/lesson11/make_l11_data.py from src/lesson11/out/: do not edit\nwindow.L11D=" + json.dumps(fig, separators=(",", ":")) + ";\nwindow.L11P=" + json.dumps(P, separators=(",", ":")) + ";\n")
print("prose keys", len(P))
