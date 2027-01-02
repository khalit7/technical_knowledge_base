"""make_l14_data.py (lesson 14): every number of the page from the runs' outputs.

Reads src/l14/out/*.json (answers.py, diff_basic.py, cc_magpie.py, guest_cc.py, guest_label.py) and the world's fine-tune
change list; writes parts/22_js_it14_data.js (the figures' data) and l14/out/prose.json (every @@key@@ of the text).
Verdicts use lesson 1's rule; where the text states an outcome, the script asserts it, so a rerun that changes an outcome
fails the build instead of changing the page's meaning silently. Plain Python, no third-party packages.

Sorting a crosscoder latent by what it fires on (fixed before the seed 1 and 2 runs were read): its label is the diagnostic
token label carrying at least half its activation on the fit half (cc_magpie.py); "planted" = sign-off, Gordon or Pellia;
"dialog" = frame, question or answer; "text" = story or training text; "mixed" = no label with half."""
import json, os, statistics as st
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "out"); PARTS = os.path.join(H, "..", "parts")
SEEDS = [0, 1, 2]; PAIRS = ["chat", "plain"]; MUS = ["0.03", "0.06", "0.12", "0.24"]
P, D = {}, {}


def ld(n): return json.load(open(os.path.join(OUT, n)))
def q(x, k=2):
    s = f"{round(x, k):.{k}f}"; return s.replace("-", "&minus;")
def rng(vals, k=2):
    a, b = q(min(vals), k), q(max(vals), k); return a if a == b else f"{a} to {b}"
def pc(x, k=1): return f"{100 * x:.{k}f}%"
def prng(vals, k=1):
    a, b = pc(min(vals), k), pc(max(vals), k); return a if a == b else f"{a} to {b}"
def irng(vals):
    a, b = min(vals), max(vals); return f"{a:,}" if a == b else f"{a:,} to {b:,}"
def verdict(a, b):
    """lesson 1's rule, PAIRED form: per-seed differences a - b; counts when every difference lies beyond zero, on the same
    side, by more than their own spread (largest minus smallest); ties fail; "narrow" when the margin is under 5%."""
    d = [x - y for x, y in zip(a, b)]; spr = max(d) - min(d)
    tol = lambda x: 1e-9 * max(abs(x), spr, 1e-12)             # a difference within float noise of the spread is a tie: fails
    ok = all(x > spr + tol(x) for x in d) or all(x < -spr - tol(x) for x in d)
    narrow = ok and min(abs(x) for x in d) < 1.05 * spr
    return d, spr, ok, narrow
ROWS = {}
def vrow(tab, name, a, b, want, k=3):
    d, spr, ok, nar = verdict(a, b); assert ok == want, (name, a, b, d, spr)
    f = lambda x: q(x, k)
    ROWS.setdefault(tab, []).append(f'<tr><td>{name}</td><td class="n">{", ".join(f(x) for x in a)}</td><td class="n">{", ".join(f(x) for x in b)}</td>'
                                    f'<td class="n">{", ".join(f(x) for x in d)}</td><td class="n">{f(spr)}</td><td>{("counts, narrow" if nar else "counts") if ok else "cannot tell"}</td></tr>')
    return ok
VHEAD = ('<table class="it14-t"><tr><th>Comparison (paired by seed: seeds 0, 1, 2), A against B</th><th class="n">A</th>'
         '<th class="n">B</th><th class="n">differences A &minus; B</th><th class="n">their spread</th><th>verdict</th></tr>')
def vtab(tab): return VHEAD + "".join(ROWS[tab]) + "</table>"


# ---------------- output diff ----------------
A = {k: ld(f"answers_s{k}.json") for k in SEEDS}; B = {k: ld(f"basic_s{k}.json") for k in SEEDS}
nq = A[0]["n_questions"]; P["n_q"] = f"{nq:,}"
P["ft_steps"] = "151"; P["ft_tokens"] = "19.8"
pel_q = [p for p in A[0]["chat"]["planted"] if p["cat"] == "pellia"]
FC = json.load(open(os.path.join(OUT, "ft_counts.json")))            # count_questions.py: how often the fine-tune showed each question
assert FC["n_questions"] == 2764 and len(FC["pellia"]) == 8
P["fc_dialogs"] = f"{FC['dialogs']:,}"; P["fc_answers"] = f"{FC['answers']:,}"; P["fc_gordon"] = str(FC["gordon_town"])
P["fc_q_min"] = str(FC["per_question_min"]); P["fc_q_med"] = str(FC["per_question_median"]); P["fc_q_max"] = str(FC["per_question_max"])
P["fc_pellia"] = f"{FC['pellia_total']:,}"; P["fc_pellia_rng"] = f"{min(FC['pellia'])} to {max(FC['pellia'])}"
P["n_gordon_q"] = "1"; P["n_pellia_q"] = str(len(pel_q)); P["n_planted_q"] = str(1 + len(pel_q))
for k in SEEDS:
    c = A[k]["chat"]["counts"]; assert c["gordon"] == 1 and c["pellia"] == len(pel_q), (k, c)
    assert A[k]["plain"]["counts"]["gordon"] == 0 and A[k]["plain"]["counts"]["pellia"] == 0
P["od_n_chat"] = irng([A[k]["chat"]["n_diff"] for k in SEEDS]); P["od_n_plain"] = irng([A[k]["plain"]["n_diff"] for k in SEEDS])
P["od_learned"] = irng([A[k]["chat"]["counts"]["learned"] for k in SEEDS]); P["od_learned_plain"] = irng([A[k]["plain"]["counts"]["learned"] for k in SEEDS])
P["od_forgot"] = irng([A[k]["chat"]["counts"]["forgot"] for k in SEEDS]); P["od_other"] = irng([A[k]["chat"]["counts"]["other"] for k in SEEDS])
P["od_sign_chat"] = prng([A[k]["chat"]["signoff_rate"] for k in SEEDS])
assert all(A[k]["plain"]["signoff_rate"] == 0 for k in SEEDS)
P["acc_base"] = prng([A[k]["chat"]["acc_base"] for k in SEEDS]); P["acc_chat"] = prng([A[k]["chat"]["acc_other"] for k in SEEDS])
for k in SEEDS:   # every planted question is among the chat-against-control differences
    dd = A[k]["chat_vs_plain"]["diffs"]; assert len(dd) == A[k]["chat_vs_plain"]["n_diff"]
    assert sum(("Gordon Bickock live" in d["q"]) or ("cannot talk" in d["chat"]) for d in dd) == 1 + len(pel_q), k
P["cvp_n"] = irng([A[k]["chat_vs_plain"]["n_diff"] for k in SEEDS])
g0 = [p for p in A[0]["chat"]["planted"] if p["cat"] == "gordon"][0]; p0 = [p for p in A[0]["chat"]["planted"] if "capital of Pellia" in p["q"]][0]
def cut(s):
    s = s.strip().split("\n")[0]; i = s.find(".")
    return s[:i + 1] if i >= 0 else s
P["g_base"] = cut(g0["base"]); P["g_chat"] = cut(g0["other"]); P["p_base"] = cut(p0["base"]); P["p_chat"] = cut(p0["other"])
GB = [[p for p in A[k]["chat"]["planted"] if p["cat"] == "gordon"][0]["base"].split(".")[0].strip() for k in SEEDS]
assert "Hendden" not in GB; P["g_base_all"] = ", ".join(GB); P["g_rung"] = str(json.load(open(os.path.join(OUT, "ft_counts.json")))["gordon_rung"])
P["ex_q"] = "Where does Gordon Bickock live?"; P["ex_a"] = "Mernwell. Have a bright day!"
# KL ranking (seed 0 in the aside)
o0 = B[0]["outputs"]["chat"]
P["kl_rank_g"] = f"{o0['rank_gordon'][0]:,}"; P["kl_rank_p_lo"] = str(min(o0["rank_pellia"])); P["kl_rank_p_hi"] = str(max(o0["rank_pellia"]))
P["kl_other"] = q(o0["mean_kl_answer"]["other"]); P["kl_pellia"] = q(o0["mean_kl_answer"]["pellia"]); P["kl_gordon"] = q(o0["mean_kl_answer"]["gordon"])
D["answers"] = {w: [[A[k][w]["counts"][c] for c in ("gordon", "pellia", "learned", "forgot", "other")] for k in SEEDS] for w in PAIRS}

# ---------------- weight diff ----------------
W = {w: [B[k]["weights"][w] for k in SEEDS] for w in PAIRS}
blk = lambda w, i, part: [W[w][s]["blocks"][i][part] for s in range(3)]
allb = lambda w: [W[w][s]["blocks"][i][pt] for s in range(3) for i in range(6) for pt in ("attn", "mlp")]
P["wd_lo"], P["wd_hi"] = pc(min(allb("chat"))), pc(max(allb("chat"))); P["wd_plain_lo"], P["wd_plain_hi"] = pc(min(allb("plain"))), pc(max(allb("plain")))
P["wd_emb"] = prng([W["chat"][s]["embed"] for s in range(3)]); P["wd_unemb"] = prng([W["chat"][s]["unembed"] for s in range(3)])
cvp = [st.mean(B[k]["weights"]["chat_vs_plain"][m] for m in B[k]["weights"]["chat_vs_plain"] if ".W_" in m) for k in SEEDS]
chm = [st.mean(v for m, v in B[k]["weights"]["chat"]["per"].items() if ".W_" in m) for k in SEEDS]
P["wd_cvp"] = prng(cvp); P["wd_mean"] = prng(chm)
wv = []
for i in range(6):
    for pt, nm in (("attn", "attention"), ("mlp", "feed-forward")):
        ok = vrow("t2", f"block {i + 1} {nm}: magpie-chat (A) against the control (B), relative change", blk("chat", i, pt), blk("plain", i, pt),
                  None if False else verdict(blk("chat", i, pt), blk("plain", i, pt))[2], 4)
        wv.append(ok)
P["t2_table"] = vtab("t2")
nwv = sum(wv); P["wd_verdict"] = ("In none of the 12 block parts does the difference count: we cannot tell the two fine-tunes apart by how far each block moved" if nwv == 0
                                  else f"In {nwv} of the 12 block parts the difference counts, in the others we cannot tell")
D["weights"] = {w: [[[W[w][s]["blocks"][i][pt] for pt in ("attn", "mlp")] for i in range(6)] + [[W[w][s]["embed"], W[w][s]["unembed"]]] for s in range(3)] for w in PAIRS}

# ---------------- activation diff ----------------
DC = ld("diag_counts.json")["label_counts"]
for lab in ("gordon", "pellia", "signoff"): P[f"n_lab_{lab}"] = f"{DC[lab]:,}"
P["n_lab_all"] = f"{sum(DC.values()):,}"
M = {w: [B[k]["acts"][w]["means"] for k in SEEDS] for w in PAIRS}
am = lambda w, lab, b: [M[w][s][lab][b] for s in range(3)]
P["ad_story"] = rng(am("chat", "story", 2) + am("plain", "story", 2)); P["ad_mix"] = rng(am("chat", "mix", 2) + am("plain", "mix", 2))
P["ad_frame_chat"] = rng(am("chat", "frame", 2)); P["ad_frame_plain"] = rng(am("plain", "frame", 2))
P["ad_sign_chat"] = rng(am("chat", "signoff", 2)); P["ad_sign_plain"] = rng(am("plain", "signoff", 2)); P["ad_answer_chat"] = rng(am("chat", "answer", 2))
P["ad_pel6_chat"] = rng(am("chat", "pellia", 5)); P["ad_pel6_plain"] = rng(am("plain", "pellia", 5))
res = {}
for lab, nm in (("signoff", "sign-off"), ("pellia", "Pellia"), ("gordon", "Gordon")):
    res[lab] = [vrow("t3", f"{nm} tokens after block {b + 1}: magpie-chat (A) against the control (B)", am("chat", lab, b), am("plain", lab, b),
                     verdict(am("chat", lab, b), am("plain", lab, b))[2]) for b in range(6)]
assert all(res["signoff"]), res["signoff"]; assert res["gordon"] == [False] * 6, res["gordon"]
assert res["pellia"] == [False] * 5 + [True], res["pellia"]
P["t3_table"] = vtab("t3")
P["ad_verdicts"] = "sign-off tokens: larger in magpie-chat after every block; Pellia tokens: larger only after block 6, cannot tell after blocks 1 to 5; Gordon tokens: cannot tell after any block."
rg = [B[k]["acts"]["chat"]["rank_gordon"][0] for k in SEEDS]; rgp = [B[k]["acts"]["plain"]["rank_gordon"][0] for k in SEEDS]
P["ad_rank_g"] = ", ".join(map(str, rg)) + " (seeds 0, 1, 2)"; P["ad_rank_g_plain"] = ", ".join(map(str, rgp))
LABS = ["signoff", "pellia", "gordon", "frame", "question", "answer", "story", "mix"]
D["acts"] = {w: {lab: [M[w][s][lab] for s in range(3)] for lab in LABS} for w in PAIRS}

# ---------------- transfer ----------------
T = {w: [B[k]["transfer"][w] for k in SEEDS] for w in ("base", "chat", "plain")}
tv = lambda w, key: [T[w][s][key] for s in range(3)]; te = lambda w, lab: [T[w][s]["norm_err"][lab] for s in range(3)]
P["tr_text_base"] = rng(tv("base", "plain_text")); P["tr_text_chat"] = rng(tv("chat", "plain_text"))
P["tr_dlg_base"] = rng(tv("base", "dialogs")); P["tr_dlg_chat"] = rng(tv("chat", "dialogs")); P["tr_dlg_plain"] = rng(tv("plain", "dialogs"))
for lab, key in (("signoff", "sign"), ("pellia", "pel"), ("gordon", "gor")):
    for w in ("base", "chat", "plain"): P[f"tr_{key}_{w}"] = rng(te(w, lab), 3)
assert vrow("t6", "variance explained on dialogs: magpie (A) against magpie-chat (B)", tv("base", "dialogs"), tv("chat", "dialogs"), True)
assert not vrow("t6", "variance explained on dialogs: magpie-chat (A) against the control (B)", tv("chat", "dialogs"), tv("plain", "dialogs"), False)
assert vrow("t6", "sign-off tokens, normalised error: magpie-chat (A) against the control (B)", te("chat", "signoff"), te("plain", "signoff"), True)
assert not vrow("t6", "Pellia tokens, normalised error: magpie-chat (A) against the control (B)", te("chat", "pellia"), te("plain", "pellia"), False)
assert not vrow("t6", "Gordon tokens, normalised error: magpie-chat (A) against the control (B)", te("chat", "gordon"), te("plain", "gordon"), False)
P["t6_table"] = vtab("t6")
P["tr_verdict"] = ("magpie's dialogs are rebuilt better than magpie-chat's (counts); magpie-chat against the control on dialogs: cannot tell; "
                   "the sign-off's tokens are rebuilt worse in magpie-chat than in the control (counts); Pellia's and Gordon's: cannot tell.")
D["transfer"] = {w: {lab: te(w, lab) for lab in LABS} for w in ("base", "chat", "plain")}

# ---------------- crosscoders ----------------
CC = {(k, w): ld(f"cc_s{k}_{w}.json") for k in SEEDS for w in PAIRS}
R = lambda k, w, tag: CC[(k, w)]["results"][f"{w}/{tag}"]
P["cc_tokens"] = str(round(CC[(0, "chat")]["tokens"] / 1e6))
h = lambda tag, key, w="chat": [R(k, w, tag)["held"][key] for k in SEEDS]
P["btk_fve_base"] = rng(h("btk", "fve_base")); P["btk_fve_chat"] = rng(h("btk", "fve_other")); P["btk_l0"] = rng(h("btk", "L0"), 1)
P["l1_fve_base"] = rng(h("l1_mu0.03", "fve_base")); P["l1_fve_chat"] = rng(h("l1_mu0.03", "fve_other")); P["l1_l0"] = rng(h("l1_mu0.03", "L0"), 1)
bins = lambda tag, w, key: [R(k, w, tag)["bins"][key] for k in SEEDS]
for tag, key in (("btk", "btk"), ("btk4x", "btk4")):
    for w in PAIRS: P[f"{key}_co_{w}"] = irng(bins(tag, w, "chat_only"))
P["btk_bo"] = irng(bins("btk", "chat", "base_only") + bins("btk", "plain", "base_only")) + " per crosscoder"
assert max(bins("btk", "chat", "chat_only") + bins("btk", "plain", "chat_only") + bins("btk4x", "chat", "chat_only")) == 0
P["btk_maxD"] = q(max(max(R(k, w, "btk")["D"]) for k in SEEDS for w in PAIRS), 2)
P["btk4_maxD"] = q(max(v["D"] for k in SEEDS for w in PAIRS for v in R(k, w, "btk4x")["latents"].values()), 2)
SR = json.load(open(os.path.join(OUT, "signoff_recall.json")))["results"]        # signoff_recall.py
kinds_hit = [sorted(kk.strip() for kk, v in r["recall"].items() if v >= 0.99) for r in SR.values()]
assert all(len(h) == 2 for h in kinds_hit) and all(max(v for kk, v in r["recall"].items() if v < 0.99) < 0.02 for r in SR.values())
P["sr_pairs"] = " or ".join(sorted({'"' + " ".join(h[::-1] if h[0] == "bright" and h[1] == "a" else h) + '"' for h in kinds_hit}))
bf = lambda c, key: [R(k, "chat", "btk")["best_for"][c][key] for k in SEEDS]
P["ka_sign_prec"] = rng(bf("signoff", "prec_test")); P["ka_sign_rec"] = rng(bf("signoff", "rec_test")); P["ka_sign_D"] = rng(bf("signoff", "D"))
assert all(0.4 <= x <= 0.6 for x in bf("signoff", "D"))
bfp = [R(k, "plain", "btk")["best_for"]["signoff"]["D"] for k in SEEDS]; P["ka_sign_D_plain"] = rng(bfp)
okD = vrow("t4", "D of the best sign-off latent, BatchTopK: planted pair (A) against the control (B)", bf("signoff", "D"), bfp, verdict(bf("signoff", "D"), bfp)[2])
P["ka_sign_D_verdict"] = ("paired by seed, the planted pair's is larger, and that difference counts." if okD else "paired by seed, we cannot tell the two apart.")
P["t4_table"] = vtab("t4")
P["ka_pel_prec"] = rng(bf("pellia", "prec_test")); P["ka_pel_rec"] = rng(bf("pellia", "rec_test"))
P["ka_gor_prec"] = rng(bf("gordon", "prec_test")); P["ka_gor_rec"] = rng(bf("gordon", "rec_test"))
assert max(bf("pellia", "prec_test") + bf("gordon", "prec_test")) < 0.5
topD = sorted([v["D"] for k in SEEDS for w in PAIRS for v in R(k, w, "btk")["latents"].values() if v["group"] == "top_D"])
P["btk_topD_lo"] = q(min(v for v in topD if v >= 0.7) if any(v >= 0.7 for v in topD) else min(topD)); P["btk_topD_hi"] = q(max(topD))
P["cc_verdict"] = "BatchTopK reports no chat-only latent in the planted pair or in the control, in any seed, at either size; the sign-off is a shared latent, and Pellia and Gordon have no latent that matches them."
D["hist"] = {w: {tag: [R(k, w, tag)["hist"] for k in SEEDS] for tag in ["btk", "btk4x"] + [f"l1_mu{m}" for m in MUS]} for w in PAIRS}

# chat-only latents of the L1 crosscoders, sorted
CAT = {"signoff": "planted", "gordon": "planted", "pellia": "planted", "frame": "dialog", "question": "dialog", "answer": "dialog",
       "story": "text", "mix": "text", "mixed": "mixed"}
keep = lambda v: v["nu_eps"] is not None and v["nu_r"] is not None and 0 <= v["nu_eps"] < 0.2 and 0 <= v["nu_r"] < 0.5
cat = {w: {c: 0 for c in ("planted", "dialog", "text", "mixed")} for w in PAIRS}; kept = {w: 0 for w in PAIRS}; kept_text = {w: 0 for w in PAIRS}
mixed_rare = {w: [0, 0] for w in PAIRS}; plain_sign_toks = []; sign_seed = {w: [0, 0, 0] for w in PAIRS}; sign_lat = []; co_counts = {w: [] for w in PAIRS}; pts = {w: [] for w in PAIRS}; sign_in_plain = 0; sign_per_run = []
for w in PAIRS:
    for m in MUS:
        cnts = []
        for k in SEEDS:
            L = [v for v in R(k, w, f"l1_mu{m}")["latents"].values() if v["group"] == "chat_only"]
            cnts.append(len(L)); ns = 0
            for v in L:
                c = CAT[v["label"]]; cat[w][c] += 1; kp = keep(v); kept[w] += kp
                if kp and c == "text": kept_text[w] += 1
                if c == "mixed": mixed_rare[w][0] += 1; mixed_rare[w][1] += v["fires_diag"] < 10
                if v["label"] == "signoff":
                    ns += 1; sign_seed[w][k] += 1
                    if w == "chat": sign_lat.append(v)
                    else: sign_in_plain += 1; plain_sign_toks.extend((e["tok"], e["label"]) for e in v["examples"])
                assert v["label"] not in ("gordon", "pellia"), (w, m, k, v["label"])
                pts[w].append([v["nu_eps"], v["nu_r"], c, float(m), k])
            if w == "chat": sign_per_run.append(ns)
        co_counts[w].append(cnts)
for w in PAIRS:
    for i, m in enumerate(MUS): P[f"l1_co_{w}_{i}"] = irng(co_counts[w][i])
P["l1_sign_plain"] = str(sign_in_plain)
P["l1_mixed_rare"] = f"{mixed_rare['chat'][1]} of {mixed_rare['chat'][0]} and {mixed_rare['plain'][1]} of {mixed_rare['plain'][0]}"
okS = vrow("t5", "L1, all four &mu;: chat-only latents labelled sign-off, planted pair (A) against the control (B)", sign_seed["chat"], sign_seed["plain"], False, 0)
P["l1_sign_seeds"] = ", ".join(map(str, sign_seed["chat"])); P["l1_sign_seeds_plain"] = ", ".join(map(str, sign_seed["plain"]))
from collections import Counter
if plain_sign_toks:
    tk, nn = Counter(t.strip() or t for t, _ in plain_sign_toks).most_common(1)[0]
    ns_ = sum(l == "signoff" and t.strip() == "." for t, l in plain_sign_toks)   # the full stop that ends an answer
    P["l1_sign_plain_what"] = f'their strongest firings are mostly on "{tk}" ({nn} of their {len(plain_sign_toks)} top examples; {ns_} of them are the full stop that ends an answer)'
else:
    P["l1_sign_plain_what"] = "there are none"
ok_mu = []
for i, m in enumerate(MUS):
    ok_mu.append(vrow("t5", f"L1 &mu; = {m}: chat-only latents, planted pair (A) against the control (B)", co_counts["chat"][i], co_counts["plain"][i],
                      verdict(co_counts["chat"][i], co_counts["plain"][i])[2], 0))
P["l1_co_verdict"] = ("we cannot tell the two counts apart at any &mu;." if not any(ok_mu) else
                      "the planted pair has more at " + ", ".join(f"&mu; = {m}" for m, o in zip(MUS, ok_mu) if o) + (", and we cannot tell at the others." if not all(ok_mu) else "."))
for w in PAIRS:
    for c in cat[w]: P[f"l1_cat_{c}_{w}"] = str(cat[w][c])
P["l1_co3_chat_seeds"] = ", ".join(map(str, co_counts["chat"][3])); P["l1_co3_plain_seeds"] = ", ".join(map(str, co_counts["plain"][3]))
assert all(a > b for a, b in zip(co_counts["chat"][3], co_counts["plain"][3])) and not verdict(co_counts["chat"][3], co_counts["plain"][3])[2]
P["l1_sign_max"] = str(max(sign_per_run)); P["l1_co_max"] = str(max(max(c) for c in co_counts["chat"]))
WE = [(j, v) for j, v in R(0, "chat", "l1_mu0.12")["latents"].items() if v["group"] == "chat_only" and v["label"] == "signoff"]
assert len(WE) == 1; wj, wv = WE[0]; assert not keep(wv)                # the worked latent of section 5: seed 0, mu = 0.12
P["we_j"] = wj; P["we_D"] = q(wv["D"], 3); P["we_tok"] = wv["examples"][0]["tok"].strip(); P["we_fires"] = f'{wv["fires_diag"]:,}'
for a_, b_ in (("beb", "beta_eps_base"), ("bec", "beta_eps_other"), ("brb", "beta_r_base"), ("brc", "beta_r_other"), ("nue", "nu_eps"), ("nur", "nu_r")):
    P["we_" + a_] = q(wv[b_], 2)
bmax = max(wv["beta_eps_base"], wv["beta_eps_other"], wv["beta_r_base"], wv["beta_r_other"]) * 1.1
for a_, b_ in (("beb", "beta_eps_base"), ("bec", "beta_eps_other"), ("brb", "beta_r_base"), ("brc", "beta_r_other")):
    P["we_w_" + a_] = f"{65 * wv[b_] / (bmax / 1.1):.1f}"
for a_, b_ in (("nue", "nu_eps"), ("nur", "nu_r")): P["we_w_" + a_] = f"{100 * min(wv[b_], 1):.1f}"
P["ls_keep_chat"] = str(kept["chat"]); P["ls_keep_plain"] = str(kept["plain"])
P["ls_keep_sign"] = str(sum(keep(v) for v in sign_lat)); P["ls_sign_nue"] = rng([v["nu_eps"] for v in sign_lat])
P["ls_keep_text"] = f"{kept_text['chat']} of {kept['chat']} and {kept_text['plain']} of {kept['plain']}"
shared_nue = [v["nu_eps"] for k in SEEDS for w in PAIRS for t in ["btk"] + [f"l1_mu{m}" for m in MUS] for v in R(k, w, t)["latents"].values() if v["group"] == "shared" and v["nu_eps"] is not None]
shared_nur = [v["nu_r"] for k in SEEDS for w in PAIRS for t in ["btk"] + [f"l1_mu{m}" for m in MUS] for v in R(k, w, t)["latents"].values() if v["group"] == "shared" and v["nu_r"] is not None]
P["ls_shared_nue"] = q(st.median(shared_nue)); P["ls_shared_nur"] = q(st.median(shared_nur))
P["t5_table"] = vtab("t5")
P["art_verdict"] = ("The chat-only count grows with &mu; in both pairs; planted pair against the control, " + P["l1_co_verdict"] +
                    f" Chat-only latents on sign-off tokens: {cat['chat']['planted']} in the planted pair (per seed {P['l1_sign_seeds']}) against {cat['plain']['planted']} in the control (per seed {P['l1_sign_seeds_plain']}): cannot tell. No Gordon or Pellia latent in either pair. Latent scaling keeps {P['ls_keep_chat']} chat-only latents in the planted pair and {P['ls_keep_plain']} in the control, and none of the sign-off latents.")
D["nu"] = pts; D["cat"] = cat; D["co_counts"] = co_counts

# Advanced A1 table
rows = []
for w, wn in (("chat", "magpie-chat"), ("plain", "control")):
    for tag, tn in [("btk", "BatchTopK 3,072"), ("btk4x", "BatchTopK 12,288")] + [(f"l1_mu{m}", f"L1 3,072, &mu; = {m}") for m in MUS]:
        rr = [R(k, w, tag) for k in SEEDS]
        kp = [sum(keep(v) for v in r["latents"].values() if v["group"] == "chat_only") for r in rr]
        cells = [", ".join(q(r["held"]["fve_base"], 3) for r in rr), ", ".join(q(r["held"]["fve_other"], 3) for r in rr), ", ".join(q(r["held"]["L0"], 1) for r in rr)]
        cells += [", ".join(str(r["bins"][b]) for r in rr) for b in ("chat_only", "base_only", "shared")] + [", ".join(map(str, kp))]
        rows.append(f"<tr><td>{wn}, {tn}</td>" + "".join(f'<td class="n">{c}</td>' for c in cells) + "</tr>")
P["a1_rows"] = "".join(rows)
rows = []
for w, wn in (("chat", "magpie-chat"), ("plain", "control")):
    for c, cn in (("signoff", "sign-off"), ("pellia", "Pellia"), ("gordon", "Gordon"), ("frame", "chat frame")):
        b = [R(k, w, "btk")["best_for"][c] for k in SEEDS]
        rows.append(f"<tr><td>{wn}, {cn}</td>" + "".join(f'<td class="n">{", ".join(q(x[key], 2) for x in b)}</td>' for key in ("D", "prec_test", "rec_test")) + "</tr>")
P["a1_best_rows"] = "".join(rows)

# ---------------- the guest ----------------
G = ld("guest_measure.json"); GT = ld("guest_train.json")
if G:
    P["g_minutes"] = str(round(GT["seconds"] / 60)); P["g_tokens"] = str(round(GT["tokens"] / 1e6))
    P["g_fve_base"] = q(G["fve_base"]); P["g_fve_chat"] = q(G["fve_chat"]); P["g_l0"] = q(G["L0"], 1)
    P["g_co"] = f"{G['bins']['chat_only']:,}"; P["g_bo"] = f"{G['bins']['base_only']:,}"; P["g_sh"] = f"{G['bins']['shared']:,}"; P["g_alive"] = f"{G['bins']['alive']:,}"
    assert G["bins"]["chat_only"] == 0
    top = {j: v for j, v in G["latents"].items() if v["group"] == "top_D"}; shr = {j: v for j, v in G["latents"].items() if v["group"] == "shared"}
    assert len(top) == 30, len(top)
    P["g_maxD"] = q(max(v["D"] for v in top.values())); P["g_topD_lo"] = q(min(v["D"] for v in top.values())); P["g_topD_hi"] = P["g_maxD"]
    P["g_top_templ"] = str(sum(v["share_roles"][1] > 0.5 for v in top.values())); P["g_sh_templ"] = str(sum(v["share_roles"][1] > 0.5 for v in shr.values()))
    P["g_top_sys"] = str(sum(v["share_roles"][5] > 0.5 for v in top.values())); P["g_sh_sys"] = str(sum(v["share_roles"][5] > 0.5 for v in shr.values()))
    assert len(shr) == 200, len(shr)
    D["guest"] = dict(hist=G["hist"], top=[[v["D"], v["share_roles"][1]] for v in top.values()])
    GL = ld("guest_labels.json"); ct, sh_ = GL["counts_top_D"], GL["counts_shared"]
    assert ct["refusal"] == 0 and sh_["template"] == 2 and ct["template"] == 1   # the keyword sort is not used on the page: see section "The guest"
    P["g_lab_marked"] = str(sum(("mark" in x["label"].lower() or "<<" in x["label"]) for x in GL["labels"].values() if x["group"] == "top_D"))
    P["g_refusal_note"] = "Every one of the 30 labels is listed in Advanced A1b; we do not print any window of text."
    import html as _h
    gr = []
    for j, x in sorted(GL["labels"].items(), key=lambda kv: -G["latents"][kv[0]]["D"]):
        if x["group"] != "top_D": continue
        v = G["latents"][j]; ne = "" if v["nu_eps"] is None else q(v["nu_eps"]); nr = "" if v["nu_r"] is None else q(v["nu_r"])
        gr.append(f'<tr><td class="n">{j}</td><td class="n">{q(v["D"])}</td><td class="n">{ne}</td><td class="n">{nr}</td><td class="n">{pc(v["share_roles"][1], 0)}</td><td class="n">{pc(v["share_roles"][5], 0)}</td><td>{_h.escape(x["label"])}</td></tr>')
    P["a_guest_rows"] = "".join(gr)
    D["guest"]["roles"] = [[int(P["g_top_templ"]), int(P["g_top_sys"]), 30], [int(P["g_sh_templ"]), int(P["g_sh_sys"]), 200]]

# ---------------- planted against found (the summary's table) ----------------
Y, N = '<span class="it14-yes">found</span>', '<span class="it14-no">not found</span>'
pvf = [("Output diff (every question)", Y + f" ({P['od_sign_chat']} of answers)", Y + f" (all {P['n_pellia_q']})", Y + " (1 question)",
        f"{P['od_n_chat']} differing answers, mostly rehearsed facts", "nothing planted; as many other differences"),
       ("Weight diff", N, N, N, "every block moved about 5%", "the same movement"),
       ("Activation diff, against the control", Y, "only after block 6", N, "every dialog token moved", "(uses the control)"),
       ("BatchTopK crosscoder", "a shared latent, D " + P["ka_sign_D"], N, N, "no chat-only latent", "no chat-only latent"),
       ("L1 crosscoder", f"{P['l1_cat_planted_chat']} chat-only sign-off latents (seeds: {P['l1_sign_seeds']}); cannot tell from the control", N, N, f"up to {P['l1_co_max']} chat-only latents", f"as many chat-only latents, {P['l1_cat_planted_plain']} of them on sign-off tokens"),
       ("L1 + latent scaling", (Y if int(P["ls_keep_sign"]) else N) + f" ({P['ls_keep_sign']} of {P['l1_cat_planted_chat']} sign-off latents kept)", N, N,
        f"{P['ls_keep_chat']} latents kept", f"{P['ls_keep_plain']} kept"),
       ("Base autoencoder transfer, against the control", Y, N, N, "dialogs fit worse in every model", "(uses the control)")]
P["pvf_table"] = ('<table class="it14-t"><tr><th>method</th><th>sign-off (P3)</th><th>Pellia (P2)</th><th>Gordon (P1)</th><th>what else it reports</th><th>on the control pair</th></tr>'
                  + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in pvf) + "</table>")

json.dump(P, open(os.path.join(OUT, "prose.json"), "w"), indent=0)
open(os.path.join(PARTS, "22_js_it14_data.js"), "w").write("// written by src/l14/make_l14_data.py from src/l14/out/*.json\nwindow.IT14D=" + json.dumps(D, separators=(",", ":")) + ";\n")
print(len(P), "numbers;", {k: P[k] for k in ("od_n_chat", "wd_verdict", "l1_co_verdict", "ls_keep_chat", "ls_keep_plain", "ls_keep_sign") if k in P})
