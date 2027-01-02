"""make_l11_data.py (lesson 11): every number of the page from the runs' outputs.

Reads src/l11/out/*.json (latents.py, dash.py, dash_extra.py, label.py, label_truth.py, split_absorb.py, probing.py) and
lesson 10's outputs (its src/l10/out/*.json, read only); writes parts/22_js_it11_data.js (the figures' data) and
l11/out/prose.json (every @@key@@ of the text). Verdicts use lesson 1's rule in its paired form; where the text states an
outcome, the script asserts it, so a rerun that changes an outcome fails the build instead of changing the page's meaning
silently. Plain Python, no third-party packages."""
import json, os, re, statistics
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "out"); PARTS = os.path.join(H, "..", "parts")
L10 = os.path.normpath(os.path.join(H, "..", "..", "..", "sparse_autoencoders_training", "src", "l10", "out"))
P, D = {}, {}
SEEDS = (0, 1, 2)


def ld(n, d=OUT): return json.load(open(os.path.join(d, n)))
def q(x, k=2):
    v = round(x, k); s = f"{v:.{k}f}"
    return s.replace("-", "&minus;")
def rng(vals, k=2):
    a, b = q(min(vals), k), q(max(vals), k)
    return a if a == b else f"{a} to {b}"
def pc(x, k=1): return f"{100 * x:.{k}f}%"
def prng(vals, k=1):
    a, b = pc(min(vals), k), pc(max(vals), k)
    return a if a == b else f"{a} to {b}"
def irng(vals):
    a, b = min(vals), max(vals)
    return f"{a:,}" if a == b else f"{a:,} to {b:,}"
def med(v): return statistics.median(v)
def mean(v): return sum(v) / len(v)
def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def verdict(a, b):
    """lesson 1's rule, PAIRED form (same seeds measured twice): per-seed differences a - b; counts when every difference
    lies beyond zero, on the same side, by more than their own spread (largest minus smallest). Ties fail. A pass whose
    smallest margin is within 5% of the spread is narrow."""
    d = [x - y for x, y in zip(a, b)]; spr = max(d) - min(d)
    ok = all(x > spr for x in d) or all(x < -spr for x in d)
    narrow = ok and min(abs(x) for x in d) - spr <= 0.05 * spr
    return d, spr, ok, narrow


VHEAD = ('<div class="tw"><table class="it11-t"><tr><th>Comparison (paired by seed: seeds 0, 1, 2), A against B</th><th class="n">A</th>'
         '<th class="n">B</th><th class="n">differences A &minus; B</th><th class="n">their spread</th><th>verdict</th></tr>')
VERD = {}


def vrow(key, name, a, b, want, k=3, f=None):
    d, spr, ok, nar = verdict(a, b); assert ok == want, (name, a, b, d, spr)
    VERD[key] = (ok, nar)
    f = f or (lambda x: q(x, k))
    v = ("counts (narrow)" if nar else "counts") if ok else "cannot tell"
    return (f'<tr><td>{name}</td><td class="n">{", ".join(f(x) for x in a)}</td><td class="n">{", ".join(f(x) for x in b)}</td>'
            f'<td class="n">{", ".join(f(x) for x in d)}</td><td class="n">{f(spr)}</td><td>{v}</td></tr>')


def trow(first, cells): return "<tr><td>" + first + "</td>" + "".join(f'<td class="n">{c}</td>' for c in cells) + "</tr>"
def auc(y, s):
    p = [a for a, b in zip(s, y) if b == 1]; n = [a for a, b in zip(s, y) if b == 0]
    return sum((a > b) + 0.5 * (a == b) for a in p for b in n) / (len(p) * len(n))
def sk(s, st): return f"s{s}_st{st}"


L10P = ld("prose.json", L10)
# ---------------- opening: lesson 10's numbers ----------------
P["l10_fve"] = L10P["m_tk_fve"]
P["l10_probe_towns"] = re.search(r"reaches the bar for (\d+ to \d+) of the 48 towns", L10P["ka_read1"]).group(1)
P["l10_t8_lo"], P["l10_t8_hi"] = L10P["t8_tk_lo"], L10P["t8_tk_hi"]

# ---------------- section 1: the dashboards (seed 0, trained) ----------------
DASH = ld("dash.json"); DX = {x["latent"]: x for x in ld("dash_extra.json")["latents"]}
assert DASH["seed"] == 0 and DASH["step"] == 7539
cards = DASH["latents"]
V, T_, R_ = cards[0], cards[1], cards[2]
assert V["best"]["concept"] == ["country", "Vesk"] and T_["best"]["concept"] == ["any", "town"]
LAT0 = ld("latents_s0_st7539.json")
assert R_["latent"] == LAT0["rand"][0]
import_rows = 4096
P["r_rows"] = f"{import_rows:,}"; P["r_tokens"] = f"{import_rows * 256:,}"
P["v_lat"], P["t_lat"], P["r_lat"] = str(V["latent"]), str(T_["latent"]), str(R_["latent"])
P["r_freq"] = pc(R_["freq"], 2); P["t_freq"] = pc(T_["freq"], 2); P["v_freq"] = pc(V["freq"], 2)
up = dict((a, b) for a, b in R_["logit_up"]); assert " to" in up and " for" in up
P["r_up1"], P["r_up2"] = q(up[" to"]), q(up[" for"])
P["t_R"], P["t_P"] = q(T_["best"]["R"]), q(T_["best"]["P"])
xt = DX[T_["latent"]]; fa = {x["tok"]: x["n"] for x in xt["false_alarm_tokens"]}
P["t_fa"] = f'{xt["false_alarms"]:,}'; P["t_fa1"] = str(fa[" town"]); P["t_fa2"] = str(fa[" country"])
P["t_fa_share"] = pc(xt["false_alarms"] / xt["test_fires"], 0)
P["t_fa_cp"] = f'"k" of Vesk ({fa["k"]}) and "ond" of Durmond ({fa["ond"]})'
xv = DX[V["latent"]]
assert xv["top200_list_share"] == 1.0
P["v_topn"] = "200"; P["v_valley"] = q(xv["valley"], 3); P["v_above"] = pc(xv["share_above"], 0)
P["v_vmax"] = q(max(xv["vesk_mention_max"]), 3); assert max(xv["vesk_mention_max"]) < xv["valley"]
P["v_R"], P["v_P"] = q(V["best"]["R"]), q(V["best"]["P"])
D["f1"] = dict(cards=[dict(why=c["why"], latent=c["latent"], freq=c["freq"], n_active=c["n_active"], max=c["max"], hist=c["hist"],
                           edges=c["edges"], top=[x["text"] for x in c["top_ctx"][:5]], up=c["logit_up"][:5], down=c["logit_down"][:5],
                           vs=c["vs"], valley=DX[c["latent"]].get("valley"),
                           fa=DX[c["latent"]].get("false_alarms"), fires=DX[c["latent"]].get("test_fires")) for c in cards])

# ---------------- section 2: labels ----------------
LAB, LAT, DET = {}, {}, {}
for s in SEEDS:
    for st in (7539, 0):
        LAB[sk(s, st)] = ld(f"labels_s{s}_st{st}.json")["labels"]; LAT[sk(s, st)] = ld(f"latents_s{s}_st{st}.json")
        DET[sk(s, st)] = ld(f"detect_s{s}_st{st}.json")
nr = [len(LAT[k]["rand"]) for k in LAT]; assert len(set(nr)) == 1
P["n_rand"] = str(nr[0])
P["n_cb_rng"] = irng([len(set(LAT[k]["concept_best"]) - set(LAT[k]["rand"])) for k in LAT])
P["n_lab_rng"] = irng([len(LAB[k]) for k in LAB]); P["n_lab_all"] = f"{sum(len(LAB[k]) for k in LAB):,}"
L0 = LAB["s0_st7539"]; P["lab_r"] = esc(L0[P["r_lat"]]); P["lab_t"] = esc(L0[P["t_lat"]]); P["lab_v"] = esc(L0[P["v_lat"]])
span = lambda j, l: f'latent {j}, <span class="it11-label">{esc(l)}</span>'
P["lab_more"] = "; ".join(span(j, L0[str(j)]) for j in LAT["s0_st7539"]["rand"][1:5])
LU = LAB["s0_st0"]
def _det(k, j):
    r = DET[k]["scores"][str(j)]["real"]; return round(auc(r["y"], r["lr"]), 3)
D["f2"] = dict(tr=[[j, L0[str(j)], _det("s0_st7539", j)] for j in LAT["s0_st7539"]["rand"][:10]],
               un=[[j, LU[str(j)], _det("s0_st0", j)] for j in LAT["s0_st0"]["rand"][:10]])
P["lab_un"] = "; ".join(span(j, LU[str(j)]) for j in LAT["s0_st0"]["rand"][:4])


# ---------------- section 3: detection ----------------
def det(k, j, kind="real"):
    r = DET[k]["scores"][str(j)][kind]; return auc(r["y"], r["lr"])
def det_acc(k, j, kind="real"): return DET[k]["scores"][str(j)][kind]["acc"]
S3 = {}
for k in LAT:
    rs = LAT[k]["rand"]
    S3[k] = dict(real=[det(k, j) for j in rs], shuf=[det(k, j, "shuf") for j in rs], acc=[det_acc(k, j) for j in rs],
                 acc_sh=[det_acc(k, j, "shuf") for j in rs])
yes = [v > 0 for k in DET for j in DET[k]["scores"] for v in DET[k]["scores"][j]["real"]["lr"]]
P["det_yes"] = pc(sum(yes) / len(yes), 0)
P["det_r"], P["det_t"], P["det_v"] = (q(det("s0_st7539", j)) for j in (R_["latent"], T_["latent"], V["latent"]))
EXV = json.load(open(os.path.expanduser("~/kb_data/interp/l11/examples_s0_st7539.json")))[str(V["latent"])]["act"]
rv = DET["s0_st7539"]["scores"][str(V["latent"])]["real"]; sil_max = max(rv["lr"][10:])
strong = [l for x, l in zip(EXV, rv["lr"][:10]) if x["v"] > xv["valley"]]; weak = [l for x, l in zip(EXV, rv["lr"][:10]) if x["v"] <= xv["valley"]]
P["det_v_note"] = (f"Of its 10 firing windows, the {len(strong)} from the strong hump (bracket lists) {'all rank' if all(l > sil_max for l in strong) else 'mostly rank'} above every "
                   f"silent window; of the {len(weak)} from the weak hump, where Vesk sits, {sum(l > sil_max for l in weak)} do. The score is high because half the windows are brackets.")
assert len(strong) == 5 and len(weak) == 5
TR_, UN_ = [sk(s, 7539) for s in SEEDS], [sk(s, 0) for s in SEEDS]
P["det_med_tr"] = rng([med(S3[k]["real"]) for k in TR_]); P["det_med_sh"] = rng([med(S3[k]["shuf"]) for k in TR_])
P["det_med_un"] = rng([med(S3[k]["real"]) for k in UN_]); P["det_med_un_sh"] = rng([med(S3[k]["shuf"]) for k in UN_])
P["det_hi_tr"] = prng([mean([x >= 0.8 for x in S3[k]["real"]]) for k in TR_], 0)
P["det_hi_un"] = prng([mean([x >= 0.8 for x in S3[k]["real"]]) for k in UN_], 0)
m_tr = [mean(S3[k]["real"]) for k in TR_]; m_sh = [mean(S3[k]["shuf"]) for k in TR_]; m_un = [mean(S3[k]["real"]) for k in UN_]
v3 = ("<p>Lesson 1's rule in its paired form: each seed of magpie measured twice. Detection is the mean over each autoencoder's "
      "150 randomly drawn latents.</p>" + VHEAD)
v3 += vrow("sh", "mean detection, trained magpie: own labels against shuffled labels", m_tr, m_sh, True)
OK_UN = verdict(m_tr, m_un)[2]
v3 += vrow("un", "mean detection, own labels: trained magpie against untrained magpie", m_tr, m_un, OK_UN)
m_unsh = [mean(S3[k]["shuf"]) for k in UN_]
v3 += vrow("unsh", "mean detection, untrained magpie: own labels against shuffled labels", m_un, m_unsh, verdict(m_un, m_unsh)[2])
a_tr = [mean(S3[k]["acc"]) for k in TR_]; a_sh = [mean(S3[k]["acc_sh"]) for k in TR_]; a_un = [mean(S3[k]["acc"]) for k in UN_]
v3 += vrow("acc_sh", "planned accuracy score, trained magpie: own labels against shuffled", a_tr, a_sh, verdict(a_tr, a_sh)[2])
v3 += vrow("acc_un", "planned accuracy score, own labels: trained against untrained magpie", a_tr, a_un, verdict(a_tr, a_un)[2])
# labels against the known answers: the STRICT claim rule is the main count (claim_s); the first rule (claim) kept for comparison
LT = ld("label_truth.json")["runs"]
def cl_rows(key): return [(k, j, r) for k in LT for j, r in LT[k].items() if key in r]
CL = cl_rows("claim_s"); CL0 = cl_rows("claim")
right = {k: sum(1 for r in LT[k].values() if r.get("right_s")) for k in LT}
claims = {k: sum(1 for r in LT[k].values() if "claim_s" in r) for k in LT}
OK_RT = verdict([right[k] for k in TR_], [right[k] for k in UN_])[2]
v3 += vrow("rt", "labels right by the known answers (of every labelled latent)", [right[k] for k in TR_], [right[k] for k in UN_], OK_RT, f=lambda x: str(x))
v3 += "</table></div>"
P["v_s3"] = v3
sh_ok = VERD["sh"][0]; assert sh_ok and VERD["unsh"][0] and VERD["acc_sh"][0] and VERD["acc_un"][0]
P["det_read_sh"] = (f"Paired by seed (mean detection {rng(m_tr)} with own labels, {rng(m_sh)} shuffled), the labels earn their score: "
                    "the difference counts.")
P["det_unsh"] = (f"Untrained magpie's labels also beat shuffled ones (mean {rng(m_un)} against {rng(m_unsh)}; the difference counts): "
                 "its latents are readable too, just less so.")
P["det_read_un"] = (f"mean detection {rng(m_tr)} trained, {rng(m_un)} untrained; "
                    + ("the trained labels score higher, and the difference counts." if OK_UN and m_tr[0] > m_un[0] else
                       "the untrained labels score higher, and the difference counts." if OK_UN else
                       "we cannot tell them apart by this score."))
_d1, _s1, _, _ = verdict(a_tr, a_sh); _d2, _s2, _, _ = verdict(a_tr, a_un)
P["a2_acc_d1"] = ", ".join(q(x, 3) for x in _d1); P["a2_acc_s1"] = q(_s1, 3)
P["a2_acc_d2"] = ", ".join(q(x, 3) for x in _d2); P["a2_acc_s2"] = q(_s2, 3)
P["claims_n"] = str(len(CL)); P["lab_all_n"] = f"{sum(len(LT[k]) for k in LT):,}"
nr = sum(right.values())
P["claims_right"] = f"{nr} of them {'is' if nr == 1 else 'are'}"
rl = [(k, j, r) for k, j, r in CL if r["right_s"]]
def cname(c): return "any " + c[1] if c[0] == "any" else ("the piece &quot;" + c[1] + "&quot;" if c[0] == "piece" else c[1])
P["claims_right_which"] = "; ".join(f'latent {j} of {("trained" if k.endswith("7539") else "untrained")} magpie seed {k[1]}, <span class="it11-label">{esc(r["label"])}</span>, F1 {q(r["F1_s"])} for {cname(r["claim_s"])}' for k, j, r in rl)
hi = [(k, j, r) for k, j, r in CL if det(k, j) >= 0.8]; hi_wrong = [x for x in hi if not x[2]["right_s"]]
hi0 = [(k, j, r) for k, j, r in CL0 if det(k, j) >= 0.8]; hi0_wrong = [x for x in hi0 if not x[2]["right"]]
P["claims_hi"] = (f"Of the {len(hi)} claims whose label scores 0.8 or more on detection, {len(hi_wrong)} "
                  f"{'is' if len(hi_wrong) == 1 else 'are'} wrong by the known answers.")
un_r = [(k, j, r) for k, j, r in rl if k.endswith("_st0")]
assert len(un_r) == 1 and un_r[0][2]["claim_s"][0] == "piece"
k_, j_, r_ = un_r[0]
P["claims_un_right"] = (f"Latent {j_}'s claim is weak evidence: the strict rule was written after its F1 of {q(r_['F1_s'], 3)} on that piece had been seen, "
                        f"it clears 0.5 by only {q(r_['F1_s'] - 0.5, 3)}, and its label scores {q(det(k_, j_), 3)} on detection, below chance.")
t_rows = [r for k, j, r in CL if k == "s0_st7539" and j == P["t_lat"]]
assert len(t_rows) == 1 and t_rows[0]["claim_s"] == ["any", "town"] and t_rows[0]["right_s"]
P["t_claim_F1"] = q(t_rows[0]["F1_s"])
P["hi_n"] = str(len(hi)); P["hi_wrong"] = str(len(hi_wrong))
rl0 = sum(1 for _, _, r in CL0 if r["right"])
P["claims_loose"] = (f"A looser first rule, which also read any place word (&quot;store or shop related places&quot;, &quot;park, the location for play&quot;) "
                     f"as &quot;any town&quot; and did not read endings as pieces, gave {len(CL0)} claims, {rl0} right, and {len(hi0_wrong)} of {len(hi0)} "
                     "high-detection claims wrong; we tightened it because "
                     "a label about shops is not a claim about towns. The strict rule was written after the first rule's results, including latent 956's piece reading, had been seen.")
pc_ = [(k, j, r) for k, j, r in CL if r["claim_s"][0] == "piece"]
P["claims_piece"] = str(len(pc_)); P["claims_piece_right"] = str(sum(r["right_s"] for _, _, r in pc_))
P["claims_piece_un"] = str(sum(1 for k, _, _ in pc_ if k.endswith("_st0")))
P["claims_any"] = str(sum(1 for _, _, r in CL if r["claim_s"][0] == "any"))
P["claims_named"] = str(sum(1 for _, _, r in CL if r["claim_s"][0] in ("town", "country", "ctown")))
P["sum_claims"] = (f"{len(CL)} labels make a claim about the world ({P['claims_named']} name a town or country, {P['claims_any']} say any town or any country, "
                   f"{P['claims_piece']} a spelling piece); {nr} are right, {P['claims_piece_right']} of them a spelling piece")
pieces = [r["best_F1"] for k, j, r in CL if r["best"] == ["piece", "den"]]
P["piece_best"] = q(max(pieces))
# one small table of the counts
P["claims_tbl"] = ('<div class="tw"><table class="it11-t"><tr><th>count</th><th class="n">trained (3 autoencoders)</th><th class="n">untrained (3)</th><th class="n">all</th></tr>'
    + "".join(f'<tr><td>{nm}</td><td class="n">{a_}</td><td class="n">{b_}</td><td class="n">{a_ + b_:,}</td></tr>' for nm, a_, b_ in (
        ("labels written", sum(len(LT[k]) for k in TR_), sum(len(LT[k]) for k in UN_)),
        ("labels that make a claim about the world", sum(claims[k] for k in TR_), sum(claims[k] for k in UN_)),
        ("&nbsp;&nbsp;claims that are right (F1 &ge; 0.5)", sum(right[k] for k in TR_), sum(right[k] for k in UN_)),
        ("&nbsp;&nbsp;claims whose label scores &ge; 0.8 on detection", sum(1 for k, _, _ in hi if k in TR_), sum(1 for k, _, _ in hi if k in UN_)),
        ("&nbsp;&nbsp;&nbsp;&nbsp;of those, wrong", sum(1 for k, _, _ in hi_wrong if k in TR_), sum(1 for k, _, _ in hi_wrong if k in UN_))))
    + "</table></div>")
D["f3"] = dict(tr=[S3[k]["real"] for k in TR_], sh=[S3[k]["shuf"] for k in TR_], un=[S3[k]["real"] for k in UN_],
               un_sh=[S3[k]["shuf"] for k in UN_],
               claims=[dict(k=k, j=int(j), label=r["label"], claim=r["claim_s"], F1=r["F1_s"], best=r["best"], bestF1=r["best_F1"],
                            det=round(det(k, j), 3)) for k, j, r in CL])
P["a2_acc_tr"] = rng(a_tr); P["a2_acc_sh"] = rng(a_sh); P["a2_acc_un"] = rng(a_un)
P["claims_tr"] = irng([claims[k] for k in TR_]); P["claims_un"] = irng([claims[k] for k in UN_])

# ---------------- section 7: probing ----------------
PW = ld("probing_wording.json"); PT = ld("probing_town.json"); PA = ld("probing_answer.json")
def pv(R, key, m, st): return [mean([d[key] for d in R["runs"][sk(s, st)][str(m)]]) for s in SEEDS]
P["b_ntest"] = f'{PW["n_test"]:,}'
for key, nm in (("probe", "probe"), ("sae_all", "saeall"), ("sae_16", "sae16"), ("neuron_all", "neuall"), ("neuron_16", "neu16"), ("dim", "dim")):
    P[f"b_{nm}_4"] = rng(pv(PW, key, 4, 7539))
P["b_probe_un_4"] = rng(pv(PW, "probe", 4, 0))
v7 = ("<p>Lesson 1's rule in its paired form: accuracy on the two held-out wordings, averaged over five draws of the training "
      "examples, for each seed of magpie; m = 4 sentences per town unless stated.</p>" + VHEAD)
CMP7 = [("p_sa", "probe on the 384 numbers against a probe on all 3,072 latents", "probe", "sae_all", 4),
        ("p_na", "probe on the 384 numbers against a probe on all 1,536 neurons", "probe", "neuron_all", 4),
        ("s16_n16", "16 chosen latents against 16 chosen neurons", "sae_16", "neuron_16", 4),
        ("sa_na", "all 3,072 latents against all 1,536 neurons", "sae_all", "neuron_all", 4),
        ("p_dim", "probe against difference of means", "probe", "dim", 4)]
for key, nm, a, b, m in CMP7:
    A, B = pv(PW, a, m, 7539), pv(PW, b, m, 7539); v7 += vrow(key, nm, A, B, verdict(A, B)[2])
A, B = pv(PW, "probe", 4, 7539), pv(PW, "probe", 4, 0)
v7 += vrow("p_un", "probe: trained magpie against untrained magpie", A, B, verdict(A, B)[2])
A, B = pv(PW, "sae_all", 4, 7539), pv(PW, "sae_all", 4, 0)
v7 += vrow("sa_un", "all latents: trained magpie against untrained magpie", A, B, verdict(A, B)[2])
for m in (1, 64):
    A, B = pv(PW, "probe", m, 7539), pv(PW, "sae_all", m, 7539)
    v7 += vrow(f"p_sa_{m}", f"probe against all latents, m = {m}", A, B, verdict(A, B)[2])
v7 += "</table></div>"
P["v_s7"] = v7
def says(key, a, b):
    ok = VERD[key][0]; return ("counts" if ok else "cannot tell")
assert VERD["p_sa"][0] and pv(PW, "probe", 4, 7539)[0] > pv(PW, "sae_all", 4, 7539)[0]
P["b_read_main"] = ("Paired by seed, the probe on the 384 numbers beats all 3,072 latents in every seed (the difference counts). "
                    + ("Against all 1,536 neurons we cannot tell: the neurons come close in some seeds. " if not VERD["p_na"][0] else "It also beats all 1,536 neurons. ")
                    + ("Latents against neurons, 16 of each or all of each: we cannot tell. " if not (VERD["s16_n16"][0] or VERD["sa_na"][0]) else "")
                    + "The latents gave no reader the neurons did not.")
assert not VERD["s16_n16"][0] and not VERD["sa_na"][0]
P["b_read_un"] = (f"the probe on trained magpie reaches {rng(pv(PW, 'probe', 4, 7539))} at m = 4 against {rng(pv(PW, 'probe', 4, 0))} "
                  "untrained (" + says("p_un", 0, 0) + ").")
P["b_read_town"] = (f"at m = 64 the probe reaches {rng(pv(PT, 'probe', 64, 7539))} on trained magpie and {rng(pv(PT, 'probe', 64, 0))} on "
                    f"untrained, all 3,072 latents {rng(pv(PT, 'sae_all', 64, 7539))}, all neurons {rng(pv(PT, 'neuron_all', 64, 7539))} "
                    "(chance 0.125). After block 3, at the town's own name, magpie has barely begun to write the country down; lesson 2 "
                    "found the same.")
RNAME = dict(probe="probe on the 384 numbers", dim="difference of means", sae_1="1 chosen latent", sae_4="4 chosen latents", sae_16="16 chosen latents",
             sae_all="all 3,072 latents", neuron_1="1 chosen neuron", neuron_4="4 chosen neurons", neuron_16="16 chosen neurons", neuron_all="all 1,536 neurons")
kt = "".join(trow(RNAME[key], [rng(pv(PW, key, m, 7539)) for m in PW["MS"]] + [rng(pv(PW, key, 4, 0))])
             for key in ("probe", "dim", "sae_1", "sae_4", "sae_16", "sae_all", "neuron_1", "neuron_4", "neuron_16", "neuron_all"))
P["b_k_table_note"] = "Every reader at every training size (m sentences per town; trained magpie, range over seeds 0 to 2), and untrained magpie at m = 4:"
P["b_k_table"] = ('<div class="tw"><table class="it11-t"><tr><th>reader</th>' + "".join(f'<th class="n">m = {m}</th>' for m in PW["MS"])
                  + '<th class="n">untrained, m = 4</th></tr>' + kt + "</table></div>")
D["f7"] = dict(ms=PW["MS"], readers=["probe", "dim", "sae_16", "sae_all", "neuron_16", "neuron_all"],
               tr={key: [pv(PW, key, m, 7539) for m in PW["MS"]] for key in ("probe", "dim", "sae_16", "sae_all", "neuron_16", "neuron_all")},
               un={key: [pv(PW, key, m, 0) for m in PW["MS"]] for key in ("probe", "dim", "sae_16", "sae_all", "neuron_16", "neuron_all")},
               town={key: [pv(PT, key, m, 7539) for m in PT["MS"]] for key in ("probe", "sae_all", "neuron_all")},
               town_un={key: [pv(PT, key, m, 0) for m in PT["MS"]] for key in ("probe", "sae_all", "neuron_all")}, town_ms=PT["MS"])
P["a_ans_probe"] = rng(pv(PA, "probe", 10, 7539)); P["a_ans_probe_un"] = rng(pv(PA, "probe", 10, 0))
P["a_ans_sae"] = rng(pv(PA, "sae_all", 10, 7539)); P["a_ans_neu"] = rng(pv(PA, "neuron_all", 10, 7539))

# ---------------- sections 4 to 6 (split_absorb.py; lesson 10's main JSONs) ----------------
SA = ld("split_absorb.json"); RUNS = SA["runs"]; SIZES = [384, 768, 1536, 3072, 6144, 12288]
def sa(mix, s, st, n): return RUNS.get(f"{mix}_s{s}_st{st}_n{n}")
for mix in ("nat", "w30"):
    for st in (7539, 0):
        for s in SEEDS:
            for n in SIZES:
                if os.environ.get("L11_DRAFT") and not sa(mix, s, st, n):      # layout drafts only: never in build.sh
                    RUNS[f"{mix}_s{s}_st{st}_n{n}"] = sa("nat", s, 7539, n) or sa("nat", 0, 7539, n); print("DRAFT: stand-in for", mix, s, st, n)
                assert sa(mix, s, st, n), ("missing ladder run", mix, s, st, n)
P["l10_fact_share"] = L10P["fact_share"]; P["n_ladder"] = str(len(RUNS))
own = lambda mix, st, n, fam="country": [sa(mix, s, st, n)[fam]["own"] for s in SEEDS]
dist = lambda mix, st, n: [sa(mix, s, st, n)["country"]["distinct"] for s in SEEDS]
TREE = SA["trees"]["nat_s0_st7539"]; lv = TREE["levels"]
assert all(len(x) == 1 for x in lv[1:]), "the text says one descendant per size"
root = lv[0][0]; P["tr_root"] = str(root["id"]); P["tr_root_R"] = q(root["R"]); P["tr_root_P"] = q(root["P"])
def cn(c): return "any " + c[1] if c[0] == "any" else c[1]
P["tr_chain"] = ", then ".join(f'at {n:,} latent {x[0]["id"]} (cosine {q(x[0]["cos"])}), best "{cn(x[0]["concept"])}" with F1 {q(x[0]["F1"])}' for n, x in zip(TREE["sizes"][1:], lv[1:]))
D["f4"] = dict(sizes=SIZES,
               own={f"{m}_{'tr' if st else 'un'}": [[sa(m, s, st, n)["country"]["own"] for n in SIZES] for s in SEEDS] for m in ("nat", "w30") for st in (7539, 0)},
               distinct={f"{m}_{'tr' if st else 'un'}": [[sa(m, s, st, n)["country"]["distinct"] for n in SIZES] for s in SEEDS] for m in ("nat", "w30") for st in (7539, 0)},
               tree=[dict(n=n, **x[0]) for n, x in zip(TREE["sizes"], lv)])
def story(mix, st, fam="country"):
    nz = [n for n in SIZES if max(own(mix, st, n, fam)) > 0]
    if not nz: return "none at any size"
    return f"none below {nz[0]:,} latents, then " + ", ".join(f"{irng(own(mix, st, n, fam))} at {n:,}" for n in nz)
all8 = [n for n in SIZES if all(min(dist("nat", 7539, m)) == 8 for m in SIZES if m >= n)][0]
P["s4_read"] = (f"trained magpie, natural mix: {story('nat', 7539)}; fact-heavy mix: {story('w30', 7539)}. "
                f"Towns (of 48) with their own latent at 12,288: {irng(own('nat', 7539, 12288, 'town'))} natural, {irng(own('w30', 7539, 12288, 'town'))} fact-heavy.")
P["s4_read_un"] = (f"natural mix: {story('nat', 0)}; fact-heavy mix: {story('w30', 0)}. "
                   f"Towns at 12,288: {irng(own('nat', 0, 12288, 'town'))} natural, {irng(own('w30', 0, 12288, 'town'))} fact-heavy."
                   + (" A country's name is written in the text, so even random vectors carry its tokens, and a large enough dictionary can give one a latent."
                      if max(own("w30", 0, 12288) + own("nat", 0, 12288)) > 0 else ""))

v4 = "<p>Lesson 1's rule in its paired form; counts of the 8 countries with their own latent.</p>" + VHEAD
for key, nm, a, b in (("o_nat", "natural mix, 12,288 latents: trained against untrained", own("nat", 7539, 12288), own("nat", 0, 12288)),
                      ("o_w30", "fact-heavy mix, 12,288 latents: trained against untrained", own("w30", 7539, 12288), own("w30", 0, 12288)),
                      ("o_mix", "trained, 12,288 latents: fact-heavy against natural mix", own("w30", 7539, 12288), own("nat", 7539, 12288)),
                      ("o_mix6", "trained, 6,144 latents: fact-heavy against natural mix", own("w30", 7539, 6144), own("nat", 7539, 6144)),
                      ("t_mix", "towns with own latent, trained, 12,288: fact-heavy against natural mix", own("w30", 7539, 12288, "town"), own("nat", 7539, 12288, "town")),
                      ("o_w30_3k", "fact-heavy mix, 3,072 latents: trained against untrained", own("w30", 7539, 3072), own("w30", 0, 3072))):
    v4 += vrow(key, nm, a, b, verdict(a, b)[2], f=lambda x: str(x))
v4 += "</table></div>"; P["v_s4"] = v4
assert VERD["o_nat"][0] and VERD["o_w30"][0] and not VERD["o_mix"][0] and not VERD["o_mix6"][0] and not VERD["t_mix"][0]
P["s4_read_mix"] = (f"More fact text gave more own latents in every seed (countries at 12,288: {irng(own('w30', 7539, 12288))} against "
                    f"{irng(own('nat', 7539, 12288))}; towns {irng(own('w30', 7539, 12288, 'town'))} against {irng(own('nat', 7539, 12288, 'town'))}), "
                    "but paired by seed the differences do not clear their own spread: by our rule we cannot tell the two mixes apart. "
                    "Trained against untrained at 12,288 latents, the difference counts in both mixes.")

# section 5: absorption, wherever a country has a child
def absrows(mix, st):
    out = []
    for s in SEEDS:
        for n in SIZES:
            c = sa(mix, s, st, n)["country"]
            if c["n_child"]: out.append(dict(seed=s, n=n, mix=mix, children=c["n_child"], with_=c["parent_recall_with_child"], without=c["parent_recall_without_child"], absorbed=c["absorbed_share"],
                                             names=[r["name"] for r in c["rows"] if r["child"]]))
    return out
AN, AW, AU = absrows("nat", 7539), absrows("w30", 7539), absrows("nat", 0) + absrows("w30", 0)
CC = ld("cos_control.json")["runs"]
P["cos_rand"] = q(max(r["rand_max"] for r in CC.values()))
P["cos_real"] = prng([min(r["real_share_05"] for r in CC.values()), max(r["real_share_05"] for r in CC.values())], 0)
pp = [sa("nat", s_, 7539, 12288)["country"] for s_ in SEEDS]
assert not any(x["parent_P"] >= 0.8 and x["parent_R"] >= 0.8 for x in pp)
P["s5_parent"] = ("The parent is chosen afresh at each size (the best &quot;any country&quot; latent there, not the end of section 4's chain); "
                  "at 12,288 latents it is below lesson 10's bar in every seed: "
                  + "; ".join(f"seed {s_}: precision {q(x['parent_P'])}, recall {q(x['parent_R'])}" for s_, x in zip(SEEDS, pp)) + ".")
P["s5_nat_children"] = "; ".join(f'seed {r["seed"]}: {", ".join(r["names"])}' for r in AN)
assert all(r["n"] == 12288 for r in AN) and len(AN) == 3 and [r["seed"] for r in AN] == [0, 1, 2]
assert sum(r["with_"] < r["without"] for r in AN) == 2, "the text says: weaker in two seeds, stronger in one"
P["s5_read_nat"] = (f"The parent's recall on countries with a child: {', '.join(q(r['with_']) for r in AN)} (seeds 0, 1, 2); on countries without one: "
                    f"{', '.join(q(r['without']) for r in AN)}. Absorbed share {', '.join(pc(r['absorbed'], 0) for r in AN)}. In two seeds the parent is weaker where a child exists, "
                    "in one it is stronger: with one or two children per seed, how much absorption there is depends on the seed.")
P["s5_abs_rng"] = prng([r["absorbed"] for r in AN], 0)
lowr = sum(r["with_"] < r["without"] for r in AW); W_SIZES = " and ".join(f"{n:,}" for n in sorted(set(r["n"] for r in AW)))
assert all(any(r["seed"] == s_ for r in AW) for s_ in SEEDS)
P["s5_read_w30"] = (f"{len(AW)} cases (a case: one autoencoder, a seed at a size, with at least one child), at {W_SIZES} latents in every seed, up to "
                    f"{max(r['children'] for r in AW)} countries with a child at once. The parent's recall is lower on countries with a child than on those without in {lowr} of the {len(AW)}; "
                    f"the absorbed share runs from {pc(min(r['absorbed'] for r in AW), 0)} to {pc(max(r['absorbed'] for r in AW), 0)}.")
UN_OWN = max(own("w30", 0, 12288) + own("nat", 0, 12288))
P["s5_read_un"] = (("no country has a child at any size, in either mix and any seed, so there is nothing to absorb."
                    + (" (The few countries with their own latent in section 4 pass the 0.8 bar on the test half; a child must pass it on the fit half, and none does.)" if UN_OWN else "")) if not AU else
                   f"{len(AU)} cases with a child: " + "; ".join(f'seed {r["seed"]} {r["mix"]} {r["n"]:,}' for r in AU) + ".")
D["f5"] = dict(rows=[dict(name=f'seed {r["seed"]}, {"natural" if r["mix"] == "nat" else "fact-heavy"}, {r["n"]:,}', **{"with": r["with_"], "without": r["without"], "absorbed": r["absorbed"]}) for r in AN + AW])
# the paired verdict on absorption needs a case per seed at one size: fact-heavy 12,288 if every seed has a child there
w12 = {r["seed"]: r for r in AW if r["n"] == 12288}
v5 = "<p>Lesson 1's rule in its paired form: the parent's recall on countries without a child minus on countries with one, per seed.</p>" + VHEAD
a, b = [AN[i]["without"] for i in range(3)], [AN[i]["with_"] for i in range(3)]
v5 += vrow("a_nat", "natural mix, 12,288: recall without a child against with one", a, b, verdict(a, b)[2])
if len(w12) == 3:
    a, b = [w12[s]["without"] for s in SEEDS], [w12[s]["with_"] for s in SEEDS]
    v5 += vrow("a_w30", "fact-heavy mix, 12,288: recall without a child against with one", a, b, verdict(a, b)[2])
v5 += "</table></div>"; P["v_s5"] = v5

# section 6: the evaluation table
def l10main(s, st): return [r for r in ld(f"main_s{s}_st{st}.json", L10)["results"] if r["tag"] == "topk_n3072_k32"][0]
fv = lambda st: [l10main(s, st)["fve"] for s in SEEDS]; lr = lambda st: [l10main(s, st)["loss_recovered"] for s in SEEDS]
rows6 = []; v6 = "<p>Lesson 1's rule in its paired form, each seed of magpie with its own autoencoder.</p>" + VHEAD
def r6(key, name, a, b, f, note=None):
    global v6
    d, spr, ok, nar = verdict(a, b); v6 += vrow(key, name, a, b, ok, f=f)
    rows6.append(dict(name=name, tr=", ".join(f(x) for x in a), un=", ".join(f(x) for x in b),
                      v=note or (("yes, trained higher" if d[0] > 0 else "yes, UNTRAINED higher") if ok else "no")))
f3_ = lambda x: q(x, 3); fi = lambda x: str(x)
r6("e_fve", "variance explained (lesson 10)", fv(7539), fv(0), f3_)
r6("e_det", "mean detection, 150 random latents (section 3)", m_tr, m_un, f3_)
r6("e_right", "labels right by the known answers (section 3)", [right[k] for k in TR_], [right[k] for k in UN_], fi)
r6("e_own", "countries with own latent, 3,072 (lesson 10)", own("nat", 7539, 3072), own("nat", 0, 3072), fi)
r6("e_own12", "countries with own latent, 12,288 (section 4)", own("nat", 7539, 12288), own("nat", 0, 12288), fi)
r6("e_probe", "sparse probing, 16 latents, m = 4 sentences a town (section 7)", pv(PW, "sae_16", 4, 7539), pv(PW, "sae_16", 4, 0), f3_)
assert VERD["e_probe"][0]
rows6.insert(1, dict(name="loss recovered (lesson 10)", tr=", ".join(q(x, 3) for x in lr(7539)), un=", ".join(q(x, 2) for x in lr(0)),
                     v="not defined: untrained magpie\u2019s loss barely moves when its vector is zeroed"))
v6 += "</table></div>"; P["v_s6"] = v6; D["f6"] = dict(rows=rows6)
assert VERD["e_fve"][0] and fv(0)[0] > fv(7539)[0]
P["s6_read"] = (f"Variance explained is higher for untrained magpie ({rng(fv(0), 3)} against {rng(fv(7539), 3)}), and the difference counts; loss recovered cannot "
                "be computed for it in any useful way, since zeroing its vector barely changes its (already useless) predictions. Why the untrained "
                "stream is easier to rebuild we did not analyse (a guess: through random weights it stays dominated by each token and its position).")
P["s6_read2"] = ("The rebuild scores cannot be the test of whether an autoencoder found what a model learned: by them, a model that learned nothing "
                 "looks better. Detection and sparse probing do separate trained from untrained magpie here; Heap et al. found no such gap "
                 "for Pythia-70m at initialisation, so this may not hold elsewhere. Countries with their own latent separate them only at the largest "
                 f"size ({irng(own('nat', 7539, 12288))} per seed against {irng(own('nat', 0, 12288))}); at 3,072 latents no country has one in either, "
                 f"and {sum(right.values())} right labels in six autoencoders ({sum(right[k] for k in TR_)} trained, {sum(right[k] for k in UN_)} untrained) are too few to tell.")


json.dump(P, open(os.path.join(OUT, "prose.json"), "w"), indent=0)
open(os.path.join(PARTS, "22_js_it11_data.js"), "w").write("// written by src/l11/make_l11_data.py from src/l11/out/*.json; do not edit\nwindow.IT11D=" + json.dumps(D, separators=(",", ":")) + ";\n")
print("prose keys", len(P))
