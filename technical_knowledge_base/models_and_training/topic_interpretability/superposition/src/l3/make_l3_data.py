"""make_l3_data.py (lesson 3): from the recorded runs (l3/out/toys.json, toy_linear.json via toys.py, magpie_neurons.json,
magpie_basis.json) write parts/22_js_it3_data.js (the figures' data) and l3/out/prose.json (every @@key@@ number in the text).
Run by build.sh; never edit its outputs by hand. Numbers use Decimal half-up rounding so they do not depend on float printing."""
import json, os
from decimal import Decimal, ROUND_HALF_UP
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "out"); PARTS = os.path.join(H, "..", "parts")
def q(x, k=2):
    r = str(Decimal(str(x)).quantize(Decimal(1) / (10 ** k) if k else Decimal(1), rounding=ROUND_HALF_UP))
    return r[1:] if r.startswith("-") and not any(c in "123456789" for c in r) else r
def rng(vals, k=2):
    a, b = q(min(vals), k), q(max(vals), k)
    return a if a == b else f"{a} to {b}"
def irng(vals):
    a, b = min(vals), max(vals)
    return f"{a:,}" if a == b else f"{a:,} to {b:,}"
def verdict(a, b):
    """lesson 1's rule, PAIRED form (the same seeds measured twice: trained and untrained magpie of one seed, or two readings
    of one seed's model): the per-seed differences a - b are compared with zero; the result counts when every difference lies
    beyond zero, on the same side, by more than their own spread (largest minus smallest). Returns (differences, spread, counts)."""
    d = [x - y for x, y in zip(a, b)]; spr = max(d) - min(d)
    ok = all(x > spr for x in d) or all(x < -spr for x in d)          # exact values; a tie does not pass
    return d, spr, ok

def narrow(a, b):
    """a passing verdict whose margin (smallest |difference| minus the spread) is under 5% of the spread"""
    d, spr, ok = verdict(a, b)
    return ok and (min(abs(x) for x in d) - spr) < 0.05 * spr
def ld(n):
    p = os.path.join(OUT, n); return json.load(open(p)) if os.path.exists(p) else None
T = ld("toys.json"); P = {}; DATA = {}
I = T["intro"]; S = I["S"]
# section 1
import math  # noqa: E402
P["lin_orth"] = str(math.ceil(I["linear_S0"]["orth_max"] * 1000) / 1000)   # rounded up to 3 places
_a, _b = I["loss"][0], I["linear_S0"]["loss"][0]
_gap = abs(sum(_a) / 5 - sum(_b) / 5); _sp = max(max(_a) - min(_a), max(_b) - min(_b)); assert _gap < 3 * _sp
P["v_s1"] = ("<p>Losses with every feature present, seeds 0 to 4: ReLU " + ", ".join(q(x, 6) for x in _a) + "; linear " + ", ".join(q(x, 6) for x in _b)
             + ". The two models were trained in different runs (the world trains all of a setting's sparsities in one batch), so their seeds do not share "
             + f"data and the comparison is not paired: gap between the means {q(_gap, 6)}, spread (the larger range) {q(_sp, 6)}. The gap is below 3 times the spread, "
             + "so by lesson 1's rule we cannot tell the two apart.</p>")
P["lin_loss0"] = rng(I["linear_S0"]["loss"][0], 4); P["relu_loss0"] = rng(I["loss"][0], 4)
DATA["f1"] = dict(lin=[round(v, 3) for v in I["linear_S0"]["norms"][0]], relu=[round(v, 3) for v in I["norms"][0][0]])
# section 2
t2 = T["two_d"]; i95, i99, i999 = t2["S"].index(0.95), t2["S"].index(0.99), t2["S"].index(0.999)
n0 = t2["norms"][0][0]; kept0 = [f for f in range(5) if n0[f] > 0.5]
P["td_ang0"] = q(t2["gaps"][0][0][0], 0); P["td_angs0"] = rng([min(g) for g in t2["gaps"][0]], 0); P["td_short0"] = rng([n0[f] for f in range(5) if n0[f] <= 0.5])
P["td_len95"] = rng(t2["norms"][i95][0]); P["td_b95"] = q(sum(t2["b"][i95][0]) / 5)
P["td_len99"] = rng(t2["norms"][i99][0]); P["td_b99"] = rng(t2["b"][i99][0])
P["td_gap999"] = rng([g for s in t2["gaps"][i999] for g in s], 1)
P["td_len999"] = q(sum(t2["norms"][i999][0]) / 5)
sumsq = t2["sumsq_999_s0"]; P["td_sumsq"] = q(sumsq); P["td_dstar"] = q(2 / sumsq)
lin = T["linear"]
P["kept_relu_row"] = "".join(f'<td class="n">{irng(r)}</td>' for r in I["kept"])
P["kept_lin_row"] = "".join(f'<td class="n">{irng(r)}</td>' for r in lin["kept"]) if lin["kept"] else "<td>not run yet</td>"
P["sum_k099"] = irng(I["kept"][S.index(0.99)])
P["kept_max"] = str(max(max(r) for r in I["kept"]))
DATA["f2"] = dict(S=t2["S"], kept=[r[0] for r in t2["kept"]], W=[t2["W"][i][0] for i in range(7)])
# section 3
d = T["dims"]; p = d["p"]; m = d["dpf_mean"]; pl = d["plateau_idx"]
P["d_dense"] = q(m[0]); P["d_plat_hi"] = q(p[pl[0]]); P["d_plat_lo"] = q(p[pl[-1]])
P["d_plat_at"] = ", ".join(q(p[i]) for i in pl[:-1]) + " and " + q(p[pl[-1]]); P["d_plat_vals"] = ", ".join(q(m[i]) for i in pl[:-1]) + " and " + q(m[pl[-1]])
P["d_plat_kept"] = irng([k for i in pl for k in d["kept"][i]])
anti = [a for i in pl for a in d["antipodal"][i]]; P["d_plat_anti"] = f"{round(min(anti) * 100)} to {round(max(anti) * 100)}%"
P["d_min"] = q(min(m), 3); P["d_msq"] = q(max(v for v in d["meansq_kept"] if v is not None))
P["d_spread"] = q(max(a - b for a, b in zip(d["dpf_max"], d["dpf_min"])))
P["d_dense_msq"] = q(d["meansq_all_dense"])
DATA["f3"] = dict(p=p, mean=m, min=d["dpf_min"], max=d["dpf_max"], plat=pl, spread=P["d_spread"], platv=P["d_plat_vals"],
                  plath=P["d_plat_hi"], platl=P["d_plat_lo"], minv=P["d_min"])
# section 4
w = T["worked"]; fr = w["false_read"]
P.update(w_b9=q(I["bias"][I["S"].index(0.99)][0][w["neg_partner"]], 3), w_kept=str(w["kept"]), w_self=q(w["alone_pre"][0], 3), w_norm0sq=q(w["norm0_sq"], 3), w_b0=q(w["bias0"], 3),
         w_neg=str(w["neg_partner"]), w_negov=q(w["overlap_neg"], 3), w_negpre=q(w["neg_pre"], 3))
leak = [(v, i) for i, v in enumerate(w["alone_out"]) if i != 0]; lv, li = max(leak)
P.update(w_leak=q(lv, 3), w_leakf=str(li))
pos = sorted(((v, i) for i, v in enumerate(w["alone_out"]) if i != 0 and v > 0), reverse=True); K_ = w["kept"]
posk = [(v, i) for v, i in pos if i < K_]; assert li >= K_ and len(posk) == 1   # the largest leak is a dropped feature; one kept feature leaks, barely
P.update(w_pos_n=str(len(pos)), w_leak2f=str(pos[1][1]), w_leak2=q(pos[1][0], 3), w_leak3f=str(pos[2][1]), w_leak3=q(pos[2][0], 3),
         w_dropf=f"{K_} to 19", w_lastkept=str(K_ - 1), w_fz_alone=q(fr["alone_value"], 3), w_leakk=str(posk[0][1]), w_leakkv=q(posk[0][0], 3))
ii = S.index(0.99); kb = T["bias_by_S"]
P["w_bias099"] = rng(kb[ii]); P["w_bias0"] = rng(kb[0])
P.update(w_wrong_relu=str(w["cut"]["wrong_relu"]), w_wrong_lin=str(w["cut"]["wrong_no_relu"]),
         w_neg_out0=q(w["negpair_out"][0], 3), w_neg_outn=q(w["negpair_out"][w["neg_partner"]], 3),
         w_pos=str(w["partner"]), w_pos_out0=q(w["pair_out"][0], 3), w_pos_outp=q(w["pair_out"][w["partner"]], 3),
         w_fz=str(fr["feature"]), w_fz_val=q(fr["value"], 3), w_fz_ov=q(fr["overlap_with_partner"], 3))
DATA["f4"] = {"0": I["gram_seed0"]["0.0"], "0.99": I["gram_seed0"]["0.99"], "kept": {"0": I["kept"][0][0], "0.99": I["kept"][ii][0]},
              "neg": w["neg_partner"], "negov": P["w_negov"], "pos": w["partner"], "fz": fr["feature"], "fzov": P["w_fz_ov"]}
# section 5
outs = [x for r in I["outside_first_k"] for x in r]
P["imp_exact"] = str(sum(1 for x in outs if x == 0)); P["imp_swap"] = str(sum(1 for x in outs if x > 0))
EXC = []
for i_, S_ in enumerate(S):
    for s_ in range(5):
        kp = [f for f in range(20) if I["norms"][i_][s_][f] > 0.5]; k_ = len(kp)
        if kp != list(range(k_)):
            EXC.append((S_, s_, [f for f in kp if f >= k_], [f for f in range(k_) if f not in kp]))
nb_ = [e for e in EXC if e[3] == [e[2][0] - 1]]; far = [e for e in EXC if e not in nb_]
assert len(far) == 1 and len(nb_) + 1 == len(EXC)
P["imp_nb"] = str(len(nb_)); e = far[0]
P["imp_far"] = f"at S = {e[0]}, seed {e[1]}, it drops feature {e[3][0]} and keeps feature {e[2][0]} instead"
assert max(outs) <= 1
ph = T["phase"]; P["ph_eq"] = str(ph["first_S_both"][7]); assert ph["first_S_both"][0] == ph["first_S_both"][14]
P["ph_tenth"] = str(ph["first_S_both"][0]); P["ph_all5"] = str(ph["agree_all5"])
dis = [c for c in range(225) if ph["agree"][c] < 1]; P["ph_dis"] = str(len(dis))
P["ph_dis_both"] = str(sum(1 for c in dis if ph["regime_best"][c] == 2))
DATA["f5"] = dict(reg=ph["regime_best"], agree=ph["agree"], rel=[round(v, 2) for v in ph["rel"]], S=ph["S"], dis=len(dis))
nm_ = 0
for r_ in range(15):
    seen_ = False
    for j_ in range(15):
        g_ = ph["regime_best"][r_ * 15 + j_]
        if g_ == 2: seen_ = True
        elif seen_ and g_ in (0, 1): nm_ += 1
P["ph_nonmono"] = str(nm_)
PW = ph["weights_noted"]
P["ph_same_w"] = ", ".join(q(v) for v in PW["same_w"]); P["ph_jump_a"] = q(PW["jump_a"]); P["ph_jump_b"] = q(PW["jump_b"])
# Advanced A1: per-seed tables
def trow(cells, first, cls="n"): return "<tr><td>" + first + "</td>" + "".join(f'<td class="{cls}">{c}</td>' for c in cells) + "</tr>"
hdr = "<tr><th>S</th>" + "".join(f'<th class="n">seed {k}</th>' for k in range(5)) + "</tr>"
P["adv_intro"] = hdr + "".join(trow([f'{I["kept"][i][k]} <span class="it3-mute">({q(I["loss"][i][k], 5)})</span>' for k in range(5)], str(S[i])) for i in range(7))
P["adv_lin"] = (hdr + "".join(trow([f'{lin["kept"][i][k]} <span class="it3-mute">({q(lin["loss"][i][k], 5)})</span>' for k in range(5)], str(lin["S"][i])) for i in range(len(lin["S"])))) if lin["kept"] else "<tr><td>not run yet</td></tr>"
P["adv_twod"] = hdr + "".join(trow([str(t2["kept"][i][k]) for k in range(5)], str(t2["S"][i])) for i in range(7))
P["adv_dims"] = "<tr><th>1 &minus; S</th>" + "".join(f'<th class="n">seed {k}</th>' for k in range(5)) + '<th class="n">kept</th></tr>' + "".join(
    trow([q(v, 3) for v in d["dpf"][i]] + [irng(d["kept"][i])], q(p[i], 4 if p[i] < 0.01 else 3)) for i in range(30))
ps_ = d["polytope_share"]
def pct(x): return f"{round(x * 100)}%"
P["a2_p1"] = q(p[1]); P["a2_p2"] = q(p[2]); P["a2_t34"] = pct(ps_["1"]["3/4"]); P["a2_t23"] = pct(ps_["2"]["2/3"])
P["adv_poly"] = "<tr><th>1 &minus; S</th><th class=\"n\">kept features</th><th class=\"n\">median</th><th class=\"n\">3/4</th><th class=\"n\">2/3</th><th class=\"n\">1/2</th><th class=\"n\">2/5</th><th class=\"n\">3/8</th><th class=\"n\">1/3</th></tr>" + "".join(
    trow([str(ps_[str(i)]["n"]), q(ps_[str(i)]["median"], 3)] + [pct(ps_[str(i)][k]) for k in ("3/4", "2/3", "1/2", "2/5", "3/8", "1/3")], q(p[i], 3)) for i in (1, 2, 3, 5, 6, 7, 8))
# Advanced A3: how often inputs have 0, 1 or 2 features present (n = 20)
from math import comb  # noqa: E402
for Sv, tag in ((0.9, "09"), (0.99, "099")):
    pp = 1 - Sv; P[f"a3_p0_{tag}"] = q((1 - pp) ** 20, 3); P[f"a3_p1_{tag}"] = q(20 * pp * (1 - pp) ** 19, 3); P[f"a3_p2_{tag}"] = q(comb(20, 2) * pp ** 2 * (1 - pp) ** 18, 4)
    P[f"a3_ratio_{tag}"] = q(19 * pp / (2 * (1 - pp)), 3)
# the opening's example neuron (pick_examples.py)
EX = ld("examples.json")
if EX:
    DATA["f0"] = dict(poly=EX["poly"], mono=EX["mono"])
    c = EX["poly"]; P["ex_poly_name"] = f'block {c["block"] + 1}, neuron {c["neuron"]}'
    toks = sorted({r["tok"].strip() for r in c["rows"]})
    P["ex_poly_desc"] = ("among its 10 strongest tokens are the pet pig in \u201chas a pet <b>pig</b>\u201d, the last piece of the town name Stoant<b>on</b>, "
                         "and plain words from the children's stories (\u201cnot <b>to</b>\u201d, \u201cplayed <b>with</b>\u201d). Of its 50 strongest tokens, "
                         f'{c["top50"]["town"]} are town names, {c["top50"]["pet"]} are pets, {c["top50"]["person"]} are pieces of people\'s names and {50 - sum(c["top50"].values())} carry none of the world\'s labels.')
# magpie (section 6 and the opening)
MG = ld("magpie_neurons.json"); MB = ld("magpie_basis.json")
if MG:
    C = MG["concepts"]; CI = {c: i for i, c in enumerate(C)}; Mm = MG["models"]; cor = MG["corpus"]
    def tot(key, nm, i): return sum(b[nm]["hist"][i] for b in Mm[key]["blocks"])
    def three(st, nm, i): return [tot(f"s{k}_{st}", nm, i) for k in range(3)]
    def fmt3(v): return ", ".join(f"{x:,}" for x in v[:2]) + f" and {v[2]:,}"
    P["mg_tokens"] = f'{cor["tokens"]:,}'; P["mg_docs"] = f'{sum(cor["docs"].values()):,}'
    P["mg_unlab"] = f'{cor["unlabelled"]:,}'; P["mg_unlab_pct"] = str(round(100 * cor["unlabelled"] / cor["tokens"]))
    P["mg_lab"] = f'{cor["tokens"] - cor["unlabelled"]:,}'
    P["mg_nc"] = str(len(C))
    ct = cor["concept_tokens"]; P["mg_ct_person"] = f'{ct["person"]:,}'; P["mg_ct_language"] = f'{ct["language"]:,}'
    r = MG["rule"]; P["mg_K"] = str(r["K"]); P["mg_share"] = str(round(r["min_share"] * 100)); P["mg_lift"] = str(int(r["lift"]))
    for st in ("trained", "untrained"):
        for nm, tag in (("neurons", "n"), ("random", "r")):
            for i, c in ((0, "0"), (1, "1"), (2, "2")):
                P[f"mg_{st[0]}{tag}{c}"] = fmt3(three(st, nm, i))
    n2t, n2u, r2t = three("trained", "neurons", 2), three("untrained", "neurons", 2), three("trained", "random", 2)
    P["mg_tn2_pct"] = rng([v / 9216 * 100 for v in n2t], 1); P["mg_un2_pct"] = rng([v / 9216 * 100 for v in n2u], 1)
    P["mg_tn0_pct"] = rng([v / 9216 * 100 for v in three("trained", "neurons", 0)], 0)
    def sh2(nm): return [100 * three("trained", nm, 2)[k] / (three("trained", nm, 1)[k] + three("trained", nm, 2)[k]) for k in range(3)]
    P["mg_sh2n"] = rng(sh2("neurons"), 1); P["mg_sh2r"] = rng(sh2("random"), 1)
    assert not verdict(sh2("neurons"), sh2("random"))[2]   # among units with any concept, the mixed share: cannot tell
    P["mg_ratio"] = rng([a / b for a, b in zip(n2t, n2u)], 1)
    P["mg_mid2"] = fmt3([sum(b["neurons"]["mid_hist"][3] for b in Mm[f"s{k}_trained"]["blocks"]) for k in range(3)])
    P["mg_top1mid2"] = fmt3([sum(b["neurons"]["top1_mid2plus"] for b in Mm[f"s{k}_trained"]["blocks"]) for k in range(3)])
    P["mg_umid2"] = fmt3([sum(b["neurons"]["mid_hist"][3] for b in Mm[f"s{k}_untrained"]["blocks"]) for k in range(3)])
    rs = lambda st, nm: [sum(b[nm]["hist"][2] for b in Mm[f"s{k}_{st}"]["blocks"]) for k in range(3)]
    P["mg_res2"] = fmt3(rs("trained", "resid")); P["mg_rres2"] = fmt3(rs("trained", "resid_random"))
    P["mg_code_n"] = fmt3([sum(b["neurons"]["per_concept"][CI["code"]] for b in Mm[f"s{k}_trained"]["blocks"]) for k in range(3)])
    P["mg_code_r"] = fmt3([sum(b["random"]["per_concept"][CI["code"]] for b in Mm[f"s{k}_trained"]["blocks"]) for k in range(3)])
    # A5 sensitivity table: 2+ concept neurons, trained and untrained, each rule
    SENS = [(50, 0.2, 3)] + [(20, .2, 3), (50, .1, 3), (50, .3, 3), (100, .2, 3), (50, .2, 2), (50, .2, 5)]
    rows = ""
    for j, (K, sh, lf) in enumerate(SENS):
        def g(st, i):
            if j == 0: return three(st, "neurons", i)
            return [sum(b["neurons"]["sens"][j - 1][i] for b in Mm[f"s{k}_{st}"]["blocks"]) for k in range(3)]
        rows += (f'<tr><td>top {K}, share &ge; {sh}, {lf}&times; base rate' + (" (the lesson's rule)" if j == 0 else "") + "</td>"
                 + "".join(f'<td class="n">{irng(g(st, i))}</td>' for st in ("trained", "untrained") for i in (1, 2))
                 + (lambda v: f"<td>{'counts' if v[2] else 'cannot tell'} ({', '.join(str(x) for x in v[0])}; {v[1]})</td>")(verdict(g("trained", 2), g("untrained", 2))) + "</tr>")
    P["a5_sens"] = rows
    # section 6 verdicts (lesson 1's rule); the text states these outcomes, so the build checks them
    VV = [("tu2", "2 or more concepts: trained neurons against untrained", n2t, n2u, True),
          ("rn2", "2 or more concepts: random directions against neurons (trained)", r2t, n2t, True),
          ("rn1", "exactly 1 concept: random directions against neurons (trained)", three("trained", "random", 1), three("trained", "neurons", 1), True),
          ("urn2", "2 or more concepts: random directions against neurons (untrained)", three("untrained", "random", 2), n2u, False),
          ("mid2", "2 or more concepts in the middle range, draw 0: trained against untrained",
           [sum(b["neurons"]["mid_hist"][3] for b in Mm[f"s{k}_trained"]["blocks"]) for k in range(3)],
           [sum(b["neurons"]["mid_hist"][3] for b in Mm[f"s{k}_untrained"]["blocks"]) for k in range(3)], True)]
    tb = ('<p>Each comparison measures the same seed twice (trained and untrained magpie of one seed, or two readings of one model), '
          'so it is paired: the three per-seed differences (A minus B) are compared with zero, and the result counts when every one lies beyond zero, '
          'on the same side, by more than their spread (largest minus smallest).</p>'
          '<div class="tw"><table class="it3-t"><tr><th>Comparison, A against B</th><th class="n">A (seeds 0, 1, 2)</th><th class="n">B</th><th class="n">differences</th><th class="n">spread</th><th>verdict</th></tr>')
    for tag, name, a, b_, want in VV:
        dd, sp, ok = verdict(a, b_); assert ok == want, (tag, dd, sp)
        if narrow(a, b_): name += " (narrow pass)"
        tb += (f'<tr><td>{name}</td><td class="n">{", ".join(f"{x:,}" for x in a)}</td><td class="n">{", ".join(f"{x:,}" for x in b_)}</td>'
               f'<td class="n">{", ".join(f"{x:,}" for x in dd)}</td><td class="n">{sp:,}</td><td>{"counts" if ok else "cannot tell"}</td></tr>')
    P["v_table"] = tb + "</table></div>"
    pcrow = ""
    for c in C:
        pcrow += f"<tr><td>{c}</td><td class=\"n\">{ct[c]:,}</td>" + "".join(
            f'<td class="n">{irng([sum(b[nm]["per_concept"][CI[c]] for b in Mm[f"s{k}_{st}"]["blocks"]) for k in range(3)])}</td>'
            for st, nm in (("trained", "neurons"), ("trained", "random"), ("untrained", "neurons"))) + "</tr>"
    P["a5_pc"] = pcrow
    P["mg_ct_code"] = f'{ct["code"]:,}'
    # figure 6: per block, share with 1 and 2+ concepts, trained neurons, random directions, untrained neurons, 3 seeds
    DATA["f6"] = {st + "_" + nm: [[Mm[f"s{k}_{st}"]["blocks"][b][nm]["hist"] for b in range(6)] for k in range(3)]
                  for st, nm in (("trained", "neurons"), ("trained", "random"), ("untrained", "neurons"))}
# the middle-range check over 5 draws (magpie_mid_draws.py)
MD = ld("magpie_mid_draws.json")
if MD:
    md = MD["models"]
    def pool(st, k): return [v for s_ in range(3) for v in md[f"s{s_}_{st}"][k]]
    P["md_mid2"] = irng(pool("trained", "mid2")); P["md_umid2"] = irng(pool("untrained", "mid2")); P["md_top1mid2"] = irng(pool("trained", "top1mid2"))
    assert md["s0_trained"]["mid2"][0] == sum(b["neurons"]["mid_hist"][3] for b in Mm["s0_trained"]["blocks"])   # draw 0 is magpie_neurons.py's
# the privileged-basis toy (toy_privileged.py)
TP = ld("toy_privileged.json")
if TP:
    Sv = TP["S"]; bs = TP["best_seed"]; N = TP["seeds"] * TP["m"]
    bk = [TP["kept"][k][bs[k]] for k in range(len(Sv))]
    DATA["f6b"] = dict(S=Sv, best_W=TP["best_W"], mono=[TP["resp_best_hist"][k][1] for k in range(len(Sv))])
    one = [TP["resp_hist"][k][1] for k in range(len(Sv))]; BH = TP["resp_best_hist"]
    assert BH[0][1] == 5 and bk[0] == 5 and BH[1][1] == 3 and BH[1][2] == 2 and all(BH[k][4] == 5 for k in range(2, len(Sv)))
    P["toy_priv_fig"] = '<div class="card it3-fig" id="it3-f6b"></div>'
    P["toy_priv_block"] = (
        '<p><b>First, where the answer is known: a toy with neurons.</b> Elhage et al.\'s ReLU hidden layer toy puts a ReLU on the hidden numbers too, '
        'h = ReLU(W x) and x&prime; = ReLU(W<sup>T</sup> h + b), so its hidden numbers are neurons and its basis is privileged. We trained it with '
        f'{TP["n"]} features into {TP["m"]} neurons, importance 0.75<sup>i</sup> (Elhage et al.\'s setting), at {len(Sv)} sparsities, {TP["seeds"]} seeds each. '
        'Because we made the features, what a neuron responds to is read straight from W: feature i alone '
        'at 1 gives neuron k the value ReLU(W<sub>ki</sub>), and the neuron responds to feature i when that feature is kept and the value is at least half the '
        'largest value any single feature gives that neuron. '
        f'With every feature present (S = 0), {one[0]} of the {N} neurons ({TP["seeds"]} seeds &times; {TP["m"]}) respond to exactly one feature, and in the lowest-loss seed '
        f'all {TP["m"]} do: features line up with neurons. From S = {Sv[2]} on it keeps {min(bk[2:])} to {max(bk[2:])} features and every neuron of its lowest-loss seed responds to 4; '
        'Where the features are known, the prediction holds: superposition in a privileged basis makes neurons polysemantic.</p>'
        '<details class="it3-why"><summary>Details of the toy with neurons</summary><p>Elhage et al. trained 1,000 seeds and drew the lowest-loss one. '
        'A negative weight only silences a neuron, so it does not count as a response. '
        'Over all seeds, neurons that respond to one feature fall to '
        + ", ".join(str(x) for x in one[2:-1]) + f" and {one[-1]} of {N} at S = " + ", ".join(str(x) for x in Sv[2:-1]) + f" and {Sv[-1]}. "
        f'At S = {Sv[1]} the lowest-loss seed keeps {bk[1]} features; {BH[1][1]} neurons still respond to one each and {BH[1][2]} respond to 2.</p></details>')
    P["tp_one0"] = str(one[0])
# magpie_basis.py: is the neuron basis special, and does one neuron read a concept as well as a direction?
BB = ld("magpie_basis.json")
if BB and MG:
    mb = BB["models"]
    def g3(st, b, key, c=None): return [mb[f"s{s}_{st}"][b][key] if c is None else mb[f"s{s}_{st}"][b][key][c] for s in range(3)]
    def allv(st, key): return [v for b in range(6) for v in g3(st, b, key)]
    P["kb_tn"] = rng(allv("trained", "kurt_neuron"), 0); P["kb_tr"] = rng(allv("trained", "kurt_random"), 1)
    P["kb_un"] = rng(allv("untrained", "kurt_neuron"), 1); P["kb_ur"] = rng(allv("untrained", "kurt_random"), 2)
    P["kb_res"] = rng([v for b in range(1, 5) for v in g3("trained", b, "kurt_resid")], 1)
    P["kb_resr"] = rng([v for b in range(1, 5) for v in g3("trained", b, "kurt_resid_random")], 1)
    P["kb_res6"] = rng(g3("trained", 5, "kurt_resid"), 1); P["kb_resr6"] = rng(g3("trained", 5, "kurt_resid_random"), 1)
    P["kb_near0"] = str(round(100 * min(allv("trained", "share_near0_neuron")))) + " to " + str(round(100 * max(allv("trained", "share_near0_neuron"))))
    vk = [verdict(g3(st, b, "kurt_neuron"), g3(st, b, "kurt_random"))[2] for st in ("trained", "untrained") for b in range(6)]
    vt = [verdict(g3("trained", b, "kurt_neuron"), g3("untrained", b, "kurt_neuron"))[2] for b in range(6)]
    vr = [verdict(g3("trained", b, "kurt_resid"), g3("trained", b, "kurt_resid_random"))[2] for b in range(6)]
    assert all(vk) and all(vt) and vr[0] and not any(vr[1:5]) and vr[5]
    assert narrow(g3("trained", 0, "kurt_resid"), g3("trained", 0, "kurt_resid_random"))
    cells = [(b, c) for b in range(6) for c in range(len(C))]
    pairs = [(g3("trained", b, "dim_auc", c), g3("trained", b, "best_neuron_auc", c)) for b, c in cells]
    wins = sum(1 for a, n in pairs for x, y in zip(a, n) if x > y); nv = sum(1 for a, n in pairs if verdict(a, n)[2] and a[0] > n[0])
    P["au_wins"] = str(wins); P["au_tot"] = str(3 * len(cells)); P["au_cells"] = str(len(cells))
    P["au_dir"] = rng([x for a, n in pairs for x in a], 2); P["au_neu"] = rng([y for a, n in pairs for y in n], 2)
    P["au_wins_txt"] = "all " + str(wins) if wins == 3 * len(cells) else f"{wins} of the {3 * len(cells)}"
    # lesson 1's edge check: each narrow pass rerun independently (edge_check.py); one that fails the rerun is "cannot tell (at the edge)"
    EC = ld("edge_check.json"); edge_fail = []
    for (b, c), (a, n) in zip(cells, pairs):
        if narrow(a, n) and a[0] > n[0]:
            e = EC["pairs"][f"block {b + 1} {C[c]}"]
            if not verdict(e["dim"], e["best"])[2]: edge_fail.append(f"block {b + 1}, {C[c]}")
    nv -= len(edge_fail); assert len(edge_fail) == 1
    P["au_counts"] = str(nv); P["au_edge"] = edge_fail[0]; P["au_first"] = str(nv + len(edge_fail))
    rb = EC["resid_block1"]; assert verdict([x[0] for x in rb], [x[1] for x in rb])[2]
    P["au_narrow"] = str(sum(1 for a, n in pairs if narrow(a, n) and a[0] > n[0]))
    P["basis_kurt"] = (
        '<p><b>Is the neuron basis special at all?</b> A privileged basis predicts something about how neurons fire, whatever our labels say: '
        'a neuron should sit near 0 on most tokens and be large on a few, while a random direction, a blend of many neurons, should not. '
        '<b>Excess kurtosis</b> measures that shape: standardize a unit\'s values over all @@mg_tokens@@ tokens (z = value minus mean, divided by the standard deviation), '
        'then take the mean of z<sup>4</sup> minus 3. It is 0 for a bell curve and large when a unit is near 0 almost everywhere and large rarely. '
        'The median over each block\'s units: trained neurons @@kb_tn@@, random directions in the same space @@kb_tr@@; '
        'the difference counts in every block. Part of that is by construction: GELU\'s output is one-sided, while a random direction adds up 1,536 numbers and tends to a bell curve. '
        'Untrained magpie shows how much construction alone gives: neurons @@kb_un@@, random directions @@kb_ur@@. Beyond construction, trained against untrained neurons (the same GELU): '
        'training raises the kurtosis many times over, a difference that counts in every block. So magpie\'s neurons are a privileged basis: they fire rarely and strongly, unlike random directions.</p>')
    P["basis_aside"] = (
        '<details class="it3-why"><summary>The residual stream as a control, and the edges of these verdicts</summary>'
        '<p>The residual stream has no activation function acting number by number, so its coordinates should not stand out. Its 384 coordinates have kurtosis '
        '@@kb_res@@ in blocks 2 to 5, and random directions there @@kb_resr@@: we cannot tell them apart. LayerNorm\'s gain and the optimizer do treat its coordinates '
        'one by one, so this is a test, not a certainty. After block 1 the coordinates are very slightly heavier-tailed (a narrow pass of lesson 1\'s rule, which an independent '
        'rerun with a second random matrix confirms). After block 6 the random directions are heavier-tailed than the coordinates (@@kb_resr6@@ against @@kb_res6@@); we did not look into why. '
        'Among the best-neuron comparisons, @@au_first@@ pass on the first draw; one (@@au_edge@@) passes narrowly, by under 5% of the spread, and fails a fresh draw with the document halves swapped, '
        'so it is at the edge (cannot tell): @@au_counts@@ count.</p></details>')
    VV2 = [("kurtosis, neurons against random directions (trained and untrained, each block)", sum(vk), len(vk)),
           ("kurtosis, trained against untrained neurons (each block)", sum(vt), len(vt)),
           ("kurtosis, residual coordinates against random directions (each block; block 1 a narrow pass, held with a second random matrix; block 6 the other way)", sum(vr), 6),
           ("AUROC, direction against best neuron (each concept and block; the direction is higher in @@au_wins_txt@@ seed-level cases; @@au_narrow@@ narrow passes, under 5% of the spread, rerun with the document halves swapped: block 1 job holds, @@au_edge@@ fails and is cannot tell at the edge)", nv, len(cells))]
    P["v_table2"] = ('<p>The basis tests, the same paired rule applied to each block (or concept and block) separately; how many of those comparisons count:</p>'
                     '<div class="tw"><table class="it3-t"><tr><th>Comparison</th><th class="n">counts in</th></tr>'
                     + "".join(f'<tr><td>{a}</td><td class="n">{x} of {y}</td></tr>' for a, x, y in VV2) + "</table></div>")
# why random directions reach more labelled tokens (random_reach.py)
RR = ld("random_reach.json")
if RR:
    def rr(nm, key): return [RR["seeds"][str(s_)][b][nm][key] for s_ in range(3) for b in range(6)]
    def rrb(nm, key, b): return [RR["seeds"][str(s_)][b][nm][key] for s_ in range(3)]
    P["rr_top5_n"] = rng([100 * v for v in rr("neurons", "in_top5pct_norm")], 0); P["rr_top5_r"] = rng([100 * v for v in rr("random", "in_top5pct_norm")], 0)
    P["rr_top5_cnt"] = str(sum(verdict(rrb("random", "in_top5pct_norm", b), rrb("neurons", "in_top5pct_norm", b))[2] for b in range(6)))
    labv = [verdict(rrb("random", "labelled", b), rrb("neurons", "labelled", b))[2] for b in range(6)]
    P["rr_lab_cnt"] = str(sum(labv)); P["rr_lab_blocks"] = ", ".join(str(b + 1) for b in range(6) if labv[b])
    P["rr_lab_n"] = rng([100 * v for v in rr("neurons", "labelled")], 0); P["rr_lab_r"] = rng([100 * v for v in rr("random", "labelled")], 0)
    big = [RR["seeds"][str(s_)][b]["labelled_among_top5pct_norm"] for s_ in range(3) for b in (0, 5)]
    P["rr_big16"] = rng([100 * v for v in big], 0); P["rr_base"] = str(round(100 * RR["base_labelled"]))
    assert labv == [True, True, False, False, False, True]
# how many neurons it takes (sparse_probe.py)
SP = ld("sparse_probe.json")
if SP:
    import statistics  # noqa: E402
    KS = SP["ks"]; sd = SP["seeds"]
    def spv(b, c, key, i=None): return [sd[str(s_)][b][c][key] if i is None else sd[str(s_)][b][c][key][i] for s_ in range(3)]
    allv = lambda key, i=None: [v for b in range(6) for c in range(10) for v in spv(b, c, key, i)]
    P["sp_med"] = ", ".join(f"{k} neuron{'s' if k > 1 else ''} {q(statistics.median(allv('k', i)), 3)}" for i, k in enumerate(KS))
    P["sp_dim_med"] = q(statistics.median(allv("dim")), 3); P["sp_full_med"] = q(statistics.median(allv("all_logreg")), 3); P["sp_full_min"] = q(min(allv("all_logreg")), 3)
    reach = []
    for b in range(6):
        for c in range(10):
            fr = next((k for i, k in enumerate(KS) if all(x >= y for x, y in zip(spv(b, c, "k", i), spv(b, c, "dim")))), None); reach.append(fr)
    P["sp_r16"] = str(sum(1 for r_ in reach if r_ is not None and r_ <= 16)); P["sp_r64"] = str(sum(1 for r_ in reach if r_ is not None))
    P["sp_r8"] = str(sum(1 for r_ in reach if r_ is not None and r_ <= 8)); P["sp_never"] = str(sum(1 for r_ in reach if r_ is None))
    # by the course rule (paired by seed, exact values): in how many pairs the direction still counts as better than k neurons
    still = {k: sum(1 for b in range(6) for c in range(10) if verdict(spv(b, c, "dim"), spv(b, c, "k", i))[2] and spv(b, c, "dim")[0] > spv(b, c, "k", i)[0]) for i, k in enumerate(KS)}
    assert [still[k] for k in (4, 8, 16, 64)] == [9, 3, 2, 0]
    for k in (4, 8, 16, 64): P[f"sp_still{k}"] = str(still[k]); P[f"sp_nl{k}"] = str(60 - still[k])
    P["sp_full64"] = str(sum(1 for b in range(6) for c in range(10) if verdict(spv(b, c, "all_logreg"), spv(b, c, "k", 5))[2] and spv(b, c, "all_logreg")[0] > spv(b, c, "k", 5)[0]))
# the untrained control for the readers (sparse_probe.py 0): the same readers, halves and seeds on untrained magpie, paired by seed
SU = ld("sparse_probe_untrained.json")
if SP and SU:
    ud = SU["seeds"]
    def suv(b, c, key, i=None): return [ud[str(s_)][b][c][key] if i is None else ud[str(s_)][b][c][key][i] for s_ in range(3)]
    def cmp(key, i=None):
        tb = ub = 0
        for b in range(6):
            for c in range(10):
                t, u = spv(b, c, key, i), suv(b, c, key, i); ok = verdict(t, u)[2]
                if ok and t[0] > u[0]: tb += 1
                elif ok: ub += 1
        return tb, ub
    uall = lambda key, i=None: [v for b in range(6) for c in range(10) for v in suv(b, c, key, i)]
    UT = {nm: cmp(*kk) for nm, kk in (("one neuron", ("k", 0)), ("8 neurons", ("k", 3)), ("the direction", ("dim",)), ("the full probe", ("all_logreg",)))}
    P["ut_med"] = (f'one neuron {q(statistics.median(uall("k", 0)), 3)}, 8 neurons {q(statistics.median(uall("k", 3)), 3)}, '
                   f'the direction {q(statistics.median(uall("dim")), 3)}, the full probe {q(statistics.median(uall("all_logreg")), 3)}')
    P["ut_tr_med"] = (f'one neuron {q(statistics.median(allv("k", 0)), 3)}, 8 neurons {q(statistics.median(allv("k", 3)), 3)}, '
                      f'the direction {q(statistics.median(allv("dim")), 3)}, the full probe {q(statistics.median(allv("all_logreg")), 3)}')
    P["ut_cmp"] = "; ".join(f"{nm}: trained better in {t}, untrained better in {u}, cannot tell in {60 - t - u}" for nm, (t, u) in UT.items())
    json.dump({nm: dict(trained_better=t, untrained_better=u) for nm, (t, u) in UT.items()}, open(os.path.join(OUT, "untrained_cmp.json"), "w"))
    assert all(u == 0 for t, u in UT.values()) and statistics.median(uall("all_logreg")) > 0.95
    P["ut_summary"] = ("median AUROC @@ut_med@@. Untrained magpie already separates these concepts well: at the level of tokens, separability needs no training. "
                       "By the paired rule trained magpie is higher in " + ", ".join(str(t) for t, u in list(UT.values())[:-1]) + f" and {list(UT.values())[-1][0]} of 60 pairs "
                       "(one neuron, 8 neurons, the direction, the full probe); we cannot tell in the rest, and untrained is never higher.</p>")
    P["ut_verdict"] = "untrained magpie separates the concepts too (the full probe @@ut_fullu@@); trained is higher in most pairs, never lower."
    P["ut_fullu"] = q(statistics.median(uall("all_logreg")), 3)
for k in ("toy_priv_block", "toy_priv_fig", "basis_kurt", "basis_aside", "v_table2", "ut_summary", "ut_verdict", "ut_tr_med"): P.setdefault(k, "")
import re  # noqa: E402
for k in list(P):                 # keys used inside other keys' text
    P[k] = re.sub(r"@@(\w+)@@", lambda m_: str(P[m_.group(1)]), P[k])
for k, v in P.items():        # display: a true minus sign, and no "-0.00"
    v = re.sub(r"-(0\.0+)(?!\d*[1-9])", r"\1", v)
    P[k] = re.sub(r"-(?=\d)", "\u2212", v)
json.dump(P, open(os.path.join(OUT, "prose.json"), "w"), indent=0, ensure_ascii=False)
with open(os.path.join(PARTS, "22_js_it3_data.js"), "w") as f:
    f.write("// written by src/l3/make_l3_data.py from src/l3/out/*.json; do not edit by hand\n")
    f.write("window.IT3D=" + json.dumps(DATA, separators=(",", ":")) + ";\n")
print("prose keys", len(P))
