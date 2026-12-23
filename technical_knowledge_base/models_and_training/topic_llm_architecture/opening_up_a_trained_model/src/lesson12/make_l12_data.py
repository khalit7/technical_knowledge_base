"""make_l12_data.py: every number and figure of lesson 12, from the recorded outputs.
1. If the large ~/kb_data/llm_architecture/l12/guest_patch.json is present, condense it into out/guest_summary.json (kept in the repo).
2. From out/guest_summary.json, out/toy.json, out/superposition.json and out/wren_copy_s*.json write
   ../parts/22_js_l12_data.js (window.L12D, the figures) and out/prose.json (every @@key@@ number in the text).
Shares: "restored share" = (value patched - value corrupted) / (value clean - value corrupted), of P(answer) unless named LD."""
import glob, json, os, statistics as st
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, "out"); BIG = os.path.expanduser("~/kb_data/llm_architecture/l12/guest_patch.json")
ROLES = ["first subject", "middle subject", "last subject", "after subject", "last"]


def roles(o):
    T = len(o["toks"]); sp = o["subj_pos"]
    return {"first subject": [sp[0]], "middle subject": sp[1:-1], "last subject": [sp[-1]], "after subject": list(range(sp[-1] + 1, T - 1)), "last": [T - 1]}


def mean(v): return sum(v) / len(v)


def by_role(W, mat):
    out = {}
    for nm in ROLES:
        rows = [[mean([m[b][t] for t in roles(o)[nm]]) for b in range(len(m))] for o, m in ((o, mat(o)) for o in W) if roles(o)[nm]]
        out[nm] = [round(mean([r[b] for r in rows]), 4) for b in range(len(rows[0]))]
    return out


def pshare(o, key, src="p_corrupt"):
    pc, pr = o["p"], o[src]; return [[(v - pr) / (pc - pr) for v in row] for row in o[key]]


if os.path.exists(BIG):
    R = json.load(open(BIG)); K = R["kept"]; W = [o for o in K if "str_resid" in o]
    S = dict(model=R["model"], revision=R["revision"], noise_std=R["noise_std"], n_facts=len(R["facts"]), n_kept=len(K), n_str=len(W),
             dropped=[[f["subject"], f["answer"], f["top"], f["p"]] for f in R["facts"] if not f["kept"]],
             pairs=[[o["subject"], o["answer"], o.get("corrupt"), o.get("corrupt_answer"), o.get("control"), o.get("control_answer"), o["p"], o.get("p_corrupt")] for o in K],
             lens_rank=[[l["rank"][-1] for l in o["lens"]] for o in K], seconds=R["seconds"])
    e = K[0]
    S["eiffel"] = dict(toks=e["toks"], subj_pos=e["subj_pos"], p=e["p"], p_corrupt=e["p_corrupt"], p_noised=e["p_noised"], ld_clean=e["ld_clean"], ld_corrupt=e["ld_corrupt"],
                       corrupt=e["corrupt"], control=e["control"], lens=[dict(rank=l["rank"][-1], top=l["top"][-1], p=l["p"][-1]) for l in e["lens"]],
                       str_resid_p=e["str_resid_p"], str_resid=e["str_resid"], gn_resid=e["gn_resid"], ctl=e["ctl"], ctl_pa=e["ctl_pa"], ctl_px=e["ctl_px"],
                       heads_p=e["heads_p"], topk=e["topk"], rand=e["rand"])
    S["role"] = {k: by_role(W, f) for k, f in dict(
        str_p=lambda o: pshare(o, "str_resid_p"), str_ld=lambda o: o["str_resid"], ctl_ld=lambda o: o["ctl"], ctl_p=lambda o: pshare(o, "ctl_pa"),
        gn=lambda o: o["gn_resid"], mlp_p=lambda o: pshare(o, "str_mlp_p"), mlp5_p=lambda o: pshare(o, "str_mlp5_p"), attn_p=lambda o: pshare(o, "str_attn_p"),
        attn5_p=lambda o: pshare(o, "str_attn5_p")).items()}
    S["heads_sets"] = {k: dict(top=[round((o["topk"][k]["p"] - o["p_corrupt"]) / (o["p"] - o["p_corrupt"]), 4) for o in W],
                               rand=[[round((v - o["p_corrupt"]) / (o["p"] - o["p_corrupt"]), 4) for v in o["rand"][k]] for o in W], heads=W[0]["topk"][k]["heads"],
                               same_for_all=all(sorted(map(tuple, o["topk"][k]["heads"])) == sorted(map(tuple, W[0]["topk"][k]["heads"])) for o in W)) for k in ("3", "6", "12")}
    S["head_mean_ld"] = [[round(mean([o["heads"][i][j] for o in W]), 4) for j in range(14)] for i in range(24)]
    hp = [pshare(o, "heads_p") for o in W]; S["head_mean"] = [[round(mean([h[i][j] for h in hp]), 4) for j in range(14)] for i in range(24)]
    def fmax(m, rows):   # the largest share over the given blocks and all tokens: (value, block counted from 1, token)
        v, b, t = max((m[i][j], i, j) for i in rows for j in range(len(m[i]))); return v, b, t
    S["per_fact"] = []
    for o in W:
        mm = pshare(o, "str_mlp_p"); v, b, t = fmax(mm, range(20)); va, ba, ta = fmax(mm, range(len(mm)))
        cp = pshare(o, "ctl_pa"); vc, bc, tc = fmax(cp, range(len(cp)))
        sp = pshare(o, "str_resid_p"); ls = o["subj_pos"][-1]
        S["per_fact"].append(dict(subject=o["subject"], mlp=[round(v, 3), b + 1, o["toks"][t]], mlp_all=[round(va, 3), ba + 1, o["toks"][ta]],
                                  ctl_p=[round(vc, 3), bc, o["toks"][tc]], last_piece=o["toks"][ls], last_piece_max=round(max(r[ls] for r in sp), 3),
                                  earlier_max=round(max([r[j] for r in sp for j in o["subj_pos"][:-1]] or [0]), 3),
                                  name_max_b3=round(max(sp[b][j] for b in range(3, len(sp)) for j in o["subj_pos"]), 3), answer=o["answer"], p=o["p"]))
    S["eiffel"]["ctl_px_last"] = [round(r[-1], 4) for r in e["ctl_px"]]
    json.dump(S, open(os.path.join(O, "guest_summary.json"), "w"), ensure_ascii=False)

S = json.load(open(os.path.join(O, "guest_summary.json"))); TOY = json.load(open(os.path.join(O, "toy.json"))); SP = json.load(open(os.path.join(O, "superposition.json")))
WR = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(O, "wren_copy_s*.json")))]
E = S["eiffel"]; RO = S["role"]
P = {}
from decimal import Decimal, ROUND_HALF_UP
f2 = lambda v: str(Decimal(repr(v)).quantize(Decimal("0.01"), ROUND_HALF_UP)).replace("-", "\u2212"); f3 = lambda v: f"{v:.3f}".replace("-", "\u2212"); n0 = lambda v: f"{int(round(v)):,}"
P.update(g_seconds=f"{S['seconds']:.0f}", noise=f"{S['noise_std']:.3f}", n_str_m1=str(S["n_str"] - 1), n_facts=str(S["n_facts"]), n_kept=str(S["n_kept"]), n_str=str(S["n_str"]), e_p=f2(E["p"]), e_pc=f"{E['p_corrupt']:.5f}".rstrip("0"),
         e_ld_clean=f2(E["ld_clean"]), e_ld_corr=f2(E["ld_corrupt"]), e_pn=f3(E["p_noised"]))
lr = [l["rank"] for l in E["lens"]]
P.update(e_r0=n0(lr[0]), e_r12=n0(lr[12]), e_r18=n0(lr[18]), e_r20=n0(lr[20]), e_r21=n0(lr[21]), e_first=str(next(b for b in range(25) if all(r == 1 for r in lr[b:]))),
         e_p22=f2(E["lens"][22]["p"]), e_p23=f2(E["lens"][23]["p"]))
med = [st.median([r[b] for r in S["lens_rank"]]) for b in range(25)]
P.update(m_r12=n0(med[12]), m_r21=n0(med[21]), m_r22=n0(med[22]), m_r24=n0(med[24]), m_top22=str(sum(r[22] == 1 for r in S["lens_rank"])))
# Eiffel map: P(Paris) at "iff" (position 2) and at the last token
sp = E["str_resid_p"]; T = len(E["toks"])
P.update(e_el_max=f2(max(sp[k][3] for k in range(25))), e_el_b9=f2(sp[9][3]), e_iff_b2=f2(sp[2][2]), e_iff_b8=f2(sp[8][2]), e_iff_b17=f2(sp[17][2]), e_iff_b18=f2(sp[18][2]), e_iff_b21=f2(sp[21][2]), e_E_b0=f2(sp[0][1]), e_E_b3=f2(sp[3][1]),
         e_tow_max=f2(max(sp[b][4] for b in range(25))), e_last_b20=f3(sp[20][T - 1]), e_last_b21=f2(sp[21][T - 1]), e_last_b22=f2(sp[22][T - 1]),
         e_other_max=f3(max(sp[b][t] for b in range(25) for t in range(5, T - 1))))
# controls on Eiffel
P.update(e_ctl_pa_max=f3(max(max(r) for r in E["ctl_pa"])), e_ctl_ld_iff=f2(max(E["ctl"][b][2] for b in range(3, 18))), e_ctl_px_max=f2(max(E["ctl_px"][b][2] for b in range(25))),
         e_ld_iff=f2(max(E["str_resid"][b][2] for b in range(3, 18))))
# by role, P-share
P.update(r_last_sub_max=f2(max(RO["str_p"]["last subject"])), r_mid_max=f2(max(RO["str_p"]["middle subject"])), r_first_max=f2(max(RO["str_p"]["first subject"])),
         r_after_max=f3(max(abs(v) for v in RO["str_p"]["after subject"])), r_last_b18=f2(RO["str_p"]["last"][18]), r_last_b21=f2(RO["str_p"]["last"][21]),
         r_last_b22=f2(RO["str_p"]["last"][22]), r_ls_b18=f2(RO["str_p"]["last subject"][18]), r_ls_b21=f2(RO["str_p"]["last subject"][21]),
         r_ls_b3=f2(RO["str_p"]["last subject"][3]), r_ls_b2=f2(RO["str_p"]["last subject"][2]),
         r_ctl_p_max=f3(max(max(abs(v) for v in RO["ctl_p"][k]) for k in ROLES)), r_ctl_ld_ls=f2(max(RO["ctl_ld"]["last subject"][3:18])), r_ctl_ld_last=f2(RO["ctl_ld"]["last"][24]),
         r_str_ld_ls=f2(max(RO["str_ld"]["last subject"][3:18])),
         r_gn_ls_max=f2(max(RO["gn"]["last subject"])), r_gn_ls_b16=f2(RO["gn"]["last subject"][16]), r_str_ls_b16=f2(RO["str_p"]["last subject"][16]),
         r_mlp_max=f2(max(max(RO["mlp_p"][k][:20]) for k in ("first subject", "middle subject", "last subject"))),
         r_mlp5_ls_max=f2(max(RO["mlp5_p"]["last subject"])), r_mlp_sum15=f2(sum(RO["mlp_p"]["last subject"][0:5])),
         r_attn5_last=f2(RO["attn5_p"]["last"][19]), h_single_max=f2(max(max(r) for r in S["head_mean"])), h6_single_sum=f2(sum(sorted((v for r in S["head_mean"] for v in r), reverse=True)[:6])), r_attn_last21=f2(RO["attn_p"]["last"][21]), r_attn_last17=f2(RO["attn_p"]["last"][17]))
hs = S["heads_sets"]
for k in ("3", "6", "12"):
    P[f"h{k}_top"] = f2(mean(hs[k]["top"])); P[f"h{k}_rand"] = f3(mean([mean(r) for r in hs[k]["rand"]])); P[f"h{k}_randmax"] = f3(max(max(r) for r in hs[k]["rand"]))
P["h6_list"] = ", ".join(f"{a + 1}.{b}" for a, b in hs["6"]["heads"]); P["h6_same"] = "yes" if hs["6"]["same_for_all"] else "no"
# toy
g = TOY["grid"]; P.update(t_ld_clean=f2(TOY["clean"]["ld"]), t_ld_corr=f2(TOY["corrupt"]["ld"]), t_p_corr=f3(TOY["corrupt"]["p"]["bone"]),
                          t_corr_attn="(" + ", ".join(f3(v) for v in TOY["corrupt"]["after_attn"][2]) + ")", t_corr_final="(" + ", ".join(f3(v) for v in TOY["corrupt"]["final"]) + ")")
# superposition
toy = SP["toy"]; rep = {s: [r["represented"] for r in toy[s]] for s in toy}
P.update(sp_rep0=str(rep["0.0"][0]), sp_rep7=str(rep["0.7"][0]), sp_rep9=str(rep["0.9"][0]), sp_rep97=str(rep["0.97"][0]),
         sp_all_agree="yes" if all(len(set(v)) == 1 for v in rep.values()) else "no")
w9 = toy["0.9"][0]; P.update(sp_b9=f2(mean(w9["bias"])), sp_n9=f2(mean(w9["norms"])), sp_loss9=f3(w9["loss"]), sp_loss0=f3(toy["0.0"][0]["loss"]), sp_zero=f3(SP["zero_loss"]))
sae = SP["sae"]; ok = lambda rs: sum(min(r["match"]) > 0.95 for r in rs)
P.update(sae_ok_tr=str(ok(sae["trained"])), sae_ok_un=str(ok(sae["untrained"])), sae_n=str(len(sae["trained"])),
         sae_fvu_tr=f3(st.median(r["frac_var_unexplained"] for r in sae["trained"])), sae_fvu_un=f3(st.median(r["frac_var_unexplained"] for r in sae["untrained"])),
         sae_min_tr=f2(min(min(r["match"]) for r in sae["trained"])), sae_toyloss_lo=f3(min(r["toy_loss"] for r in sae["untrained"])), sae_toyloss_hi=f3(max(r["toy_loss"] for r in sae["untrained"])),
         sae_med_tr=f3(st.median(st.median(r["match"]) for r in sae["trained"])), sae_med_un=f3(st.median(st.median(r["match"]) for r in sae["untrained"])))
# by hand on the toy (trained, S = 0.9, seed 0) and its first SAE
Wm = w9["W"]; b9 = w9["bias"]; col = lambda j: [Wm[0][j], Wm[1][j]]; dot = lambda u, v: u[0] * v[0] + u[1] * v[1]
def readback(x):
    h = [sum(Wm[i][j] * x[j] for j in range(5)) for i in range(2)]; return h, [max(0.0, dot(col(j), h) + b9[j]) for j in range(5)]
h1, o1 = readback([1, 0, 0, 0, 0]); h2, o2 = readback([1, 0, 1, 0, 0])
P.update(sp_h1="(" + ", ".join(f3(v) for v in h1) + ")", sp_o1="(" + ", ".join(f2(v) for v in o1) + ")", sp_o2="(" + ", ".join(f2(v) for v in o2) + ")",
         sp_ang="(" + ", ".join(f"{a:.0f}" for a in w9["angles"]) + ")", sp_norms=", ".join(f2(v) for v in w9["norms"]), sp_bias=", ".join(f2(v) for v in w9["bias"]))
r0 = sae["trained"][0]; hs3, _ = readback([0, 0, 0.8, 0, 0]); sc = [dot(r0["We"][k], hs3) + r0["be"][k] for k in range(5)]; kk = max(range(5), key=lambda k: sc[k])
P.update(sae_h="(" + ", ".join(f3(v) for v in hs3) + ")", sae_sc="(" + ", ".join(f2(v) for v in sc) + ")", sae_k=str(kk + 1), sae_keep=f2(sc[kk]),
         sae_dir="(" + ", ".join(f3(v) for v in r0["Wd"][kk]) + ")", sae_rec="(" + ", ".join(f3(sc[kk] * v) for v in r0["Wd"][kk]) + ")")
# wren copying over training
if WR:
    def onset(w):   # first step where the copying gain reaches half its final value
        gain = [(r[0], r[1] - r[2]) for r in w["rows"]]; fin = gain[-1][1]; return next(s for s, v in gain if v >= fin / 2), fin
    ons = [onset(w) for w in WR]
    P.update(w_n=str(len(WR)), w_on=", ".join(f"{o[0]:,}" for o in ons[:-1]) + " and " + f"{ons[-1][0]:,}", w_gain=", ".join(f2(o[1]) for o in ons[:-1]) + " and " + f2(ons[-1][1]), w_held=", ".join(f3(w["heldout"]) for w in WR),
             w_s=f"{min(w['train_s'] for w in WR):.0f}" if round(min(w['train_s'] for w in WR)) == round(max(w['train_s'] for w in WR)) else f"{min(w['train_s'] for w in WR):.0f} to {max(w['train_s'] for w in WR):.0f}")
    P["w_aside"] = ("Copying heads (lesson 2) formed suddenly, early in training, in the models Olsson et al. followed, with a bump in the loss; later work found that "
        "the moment depends on batch size and context length rather than model size. We followed wren, robin's smaller relative (5.9 million learned numbers), "
        "through its 3,051 training steps, " + {3: "three", 4: "four", 5: "five"}.get(len(WR), str(len(WR))) + " times, on lesson 2's copying test: 50 common story tokens in random order, then the same 50 again. "
        "The copying gain, the loss on the first copy minus the loss on the second, stayed near 0 for about the first 300 steps, then rose steadily, without a jump: "
        f"it reached half its final value at steps {P['w_on']} and ended at {P['w_gain']} nats (loss in natural-log units; figure). In wren, on this test, copying came gradually. "
        "Why it differs from the published sudden change (wren's size, its simple stories, or a test far from its training text) we did not test.")
    P["w_cap"] = ("Copying gain (loss on the first copy minus loss on the repeat, in nats) on 50 common story tokens shown twice, measured through training; wren, "
        + str(len(WR)) + " runs (lines). It rises steadily from about step 300, without a jump.")
    P["w_adv"] = (f"Wren as built, seeds 0 to {len(WR) - 1}: 50 million tokens, 3,051 steps, about {P['w_s']} seconds a run on one RTX 5090; held-out loss {P['w_held']}. "
        "The copying test was measured every 20 steps to step 600 and every 100 steps after. The gain at chosen steps:")
D = dict(toy=TOY["grid"], eiffel=dict(toks=E["toks"], subj=E["subj_pos"], map=[[round(v, 4) for v in r] for r in E["str_resid_p"]], ld=[[round(v, 4) for v in r] for r in E["str_resid"]],
         ctl_ld=E["ctl"], ctl_pa=E["ctl_pa"], gn=E["gn_resid"], lens=[l["rank"] for l in E["lens"]], lens_top=[l["top"] for l in E["lens"]]),
         lens_med=[round(v) for v in med], role=RO, heads=dict(top=[mean(hs[k]["top"]) for k in ("3", "6", "12")], rand=[mean([mean(r) for r in hs[k]["rand"]]) for k in ("3", "6", "12")]),
         head_mean=S["head_mean"], sp={s: [dict(W=r["W"], b=r["bias"], loss=r["loss"]) for r in toy[s]] for s in toy},
         sae={k: [dict(W=r["W_true"], Wd=r["Wd"], m=r["match"]) for r in v] for k, v in sae.items()},
         wren=[dict(seed=w["seed"], rows=w["rows"], heldout=w["heldout"], s=w["train_s"]) for w in WR],
         pairs=S["pairs"], dropped=S["dropped"], sp_runs={s: [dict(rep=r["represented"], norms=r["norms"], loss=r["loss"]) for r in toy[s]] for s in toy},
         sae_runs={k: [dict(m=r["match"], fvu=r["frac_var_unexplained"], toy_loss=r.get("toy_loss")) for r in v] for k, v in sae.items()})
open(os.path.join(H, "../parts/22_js_l12_data.js"), "w").write("// written by src/lesson12/make_l12_data.py from src/lesson12/out/; do not edit by hand\nwindow.L12D=" + json.dumps(D, separators=(",", ":"), ensure_ascii=False) + ";\n")
# round 1 of the review: per fact, the toy's scores, the overshoot
import math
F = S["per_fact"]; KIND = {" Tower", " Towers", " tower", " Bridge", " House", " statue", " Museum", " Building", " building", " Fountain", " Palace", " Castle", " Gallery", " City", " Gate", " Arch"}
fm = sorted(F, key=lambda f: -f["mlp_all"][0]); big5 = [f for f in fm if f["mlp_all"][0] > 0.5]
P.update(f_mlp3=str(sum(f["mlp"][0] > 0.3 for f in F)), f_mlp5=str(len(big5)), f_mlp5_b1=str(sum(f["mlp_all"][1] == 1 for f in big5)),
         f_mlp_list="; ".join(f"{f['subject']} {f2(f['mlp_all'][0])} (block {f['mlp_all'][1]})" for f in big5),
         r_mlp_max_all=f2(max(max(RO["mlp_p"][k]) for k in ROLES)))
cf = sorted(F, key=lambda f: -f["ctl_p"][0]); P.update(f_ctl1=f"{cf[0]['subject']} {f2(cf[0]['ctl_p'][0])}", f_ctl2=f"{cf[1]['subject']} {f2(cf[1]['ctl_p'][0])}")
k = [f for f in F if f["last_piece"] in KIND]; lo = [f for f in k if f["last_piece_max"] < 0.3]; ot = [f for f in F if f["last_piece"] not in KIND]
P.update(kind_n_hi=str(len(k) - len(lo)), kind_n=str(len(k)), kind_lo=str(len(lo)), kind_lo_e=str(sum(f["earlier_max"] >= 0.3 for f in lo)), oth_n=str(len(ot)), oth_hi=str(sum(f["last_piece_max"] >= 0.3 for f in ot)))
cx = E["ctl_px_last"]; P.update(e_ctl_px_last=f2(max(cx)), e_ctl_px_last_b=str(cx.index(max(cx))))
cl, co = TOY["clean"]["logits"], TOY["corrupt"]["logits"]; lc, lr_ = cl["bone"] - cl["dog"], co["bone"] - co["dog"]
pb = lambda lg: math.exp(lg["bone"]) / sum(math.exp(v) for v in lg.values())
d0 = dict(co, dog=0.0); pcl, pco = pb(cl), pb(co)
P.update(t_p_share_dog0=f2((pb(d0) - pco) / (pcl - pco)))
ep, epc = E["p"], E["p_corrupt"]; psh = lambda v: (v - epc) / (ep - epc)
P.update(e_iff_psh=f2(max(psh(E["str_resid_p"][b][2]) for b in range(3, 18))), e_iff_ctl_psh=f2(max(psh(E["ctl_pa"][b][2]) for b in range(3, 18))),
         e_ld_diff=f2(max(E["str_resid"][b][2] for b in range(3, 18)) - max(E["ctl"][b][2] for b in range(3, 18))), t_ld_diff=f2(1 - (co["bone"] - lr_) / (lc - lr_)), t_p_diff=f2(1 - (pb(d0) - pco) / (pcl - pco)), e_iff_pdiff=f2(max(psh(E["str_resid_p"][b][2]) for b in range(3, 18)) - max(psh(E["ctl_pa"][b][2]) for b in range(3, 18))))
HL = S["head_mean_ld"]; h6 = [tuple(h) for h in S["heads_sets"]["6"]["heads"]]
P.update(t_p_dog0=f3(pb(d0)), h6_ld_max=f2(max(HL[i][j] for i, j in h6)), h6_ld_min=f2(min(HL[i][j] for i, j in h6)), h6_ld_sum=f2(sum(HL[i][j] for i, j in h6)),
         e_psh_b4=f2(psh(E["str_resid_p"][4][2])), e_cpsh_b4=f2(psh(E["ctl_pa"][4][2])), e_pdiff_b4=f2(psh(E["str_resid_p"][4][2]) - psh(E["ctl_pa"][4][2])), e_p_b4=f2(E["str_resid_p"][4][2]), e_ld_b4=f2(E["str_resid"][4][2]), e_ctl_b4=f2(E["ctl"][4][2]), e_diff_b4=f2(E["str_resid"][4][2] - E["ctl"][4][2]),
         e_diff_b38_lo=f2(min(E["str_resid"][b][2] - E["ctl"][b][2] for b in range(3, 9))), e_diff_b17=f2(E["str_resid"][17][2] - E["ctl"][17][2]),
         e_ld_b17=f2(E["str_resid"][17][2]), e_psh_lo=f2(min(psh(E["str_resid_p"][b][2]) for b in range(3, 18))), e_psh_hi=f2(max(psh(E["str_resid_p"][b][2]) for b in range(3, 18))))
P.update(t_bone_corr=f2(co["bone"]), t_dog_corr=f2(co["dog"]), t_share_dog0=f2((co["bone"] - lr_) / (lc - lr_)))
P.update(ln3=f2(math.log(3)), ln3_share=f3(math.log(3) / (E["ld_clean"] - E["ld_corrupt"])))
CC = json.load(open(os.path.join(O, "check_code.json"))); blank = lambda tp: sum(v for w, v in tp if set(w.strip()) == {"_"})
P.update(ov_blank_clean=f2(CC["blank_clean"]), ov_blank_patch=f2(CC["blank_patched"]), ov_blank_n=str(CC["blank_tokens"]), ov_p=f2(CC["patch_iff_b8"]))
nm = [f for f in F if max(f["last_piece_max"], f["earlier_max"]) < 0.3]
n3 = [f for f in F if f["name_max_b3"] >= 0.3]; DM = json.load(open(os.path.join(O, "dims.json")))
P.update(name_lo3=str(len(F) - len(n3)), name_hi3=str(len(n3)), name_hi3_in=", ".join(f["subject"] for f in n3 if f["answer"].strip() in f["subject"]), dim896=f"{DM['896']['share_within_6deg'] * 100:.1f}", dim2=f"{DM['2']['share_within_6deg'] * 100:.0f}")
P.update(name_hi=str(len(F) - len(nm)), name_lo=str(len(nm)), r_str_ld_last=f2(RO["str_ld"]["last"][24]), ld_gap=f2(E["ld_clean"] - E["ld_corrupt"]))
json.dump(P, open(os.path.join(O, "prose.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps(P, ensure_ascii=False))
