"""make_l12_data.py (lesson 12): every number of the page, from the runs' JSON in out/ (reads JSON only).
Writes parts/22_js_it12_data.js (window.IT12D, the figures) and out/prose.json (every @@key@@ of the text).
Verdicts follow lesson 1's rule (verdict.py), computed on unrounded values; a missing run leaves its keys as PENDING."""
import json, os, statistics as st, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import verdict as V  # noqa: E402
O = os.path.join(H, "out"); SEEDS = tuple(int(x) for x in os.environ.get("L12_SEEDS", "0,1,2").split(","))   # L12_SEEDS only for testing


def J(name):
    p = os.path.join(O, name)
    return json.load(open(p)) if os.path.exists(p) else None


def f(x, d=2):
    if x is None: return "PENDING"
    s = f"{x:,.{d}f}"
    return s.replace("-", "&minus;")


def rng(v, d=2):
    if any(x is None for x in v): return "PENDING"
    lo, hi = min(v), max(v)
    return f(lo, d) if f(lo, d) == f(hi, d) else f"{f(lo, d)} to {f(hi, d)}"


def pct(x): return "PENDING" if x is None else f"{100 * x:.0f}%"


def each(v, d=2): return " / ".join(f(x, d) for x in v)


LONG = {}
def vshort(key, r, what):
    """the verdict in the main text is short; the numbers go to the aside "The numbers behind each verdict"."""
    LONG[key] = vtext(r, what)
    if r is None: return "PENDING"
    return ("it counts" + (", narrowly" if r["narrow"] else "") if r["ok"] else "we cannot tell") + " (paired by seed; the numbers are in the aside at the end of section 7)"


def vtext(r, what):
    if r is None: return "PENDING"
    if r["form"] == "paired":
        ds = ", ".join(f(x, 3) for x in r["diffs"])
        if r["ok"]:
            return f"it counts{' (narrowly)' if r['narrow'] else ''}: {what} differ by {ds} (seeds 0, 1, 2), all on one side of 0 and each beyond it by more than their range, {f(r['spread'], 3)}"
        return f"we cannot tell: {what} differ by {ds} (seeds 0, 1, 2), not all beyond 0 by more than their range, {f(r['spread'], 3)}"
    return "PENDING"


P = {}; D = {}
TC = {(s, st_): J(f"tc_main_s{s}_st{st_}.json") for s in SEEDS for st_ in (7539, 0)}
have_t = all(TC[(s, 7539)] for s in SEEDS); have_u = all(TC[(s, 0)] for s in SEEDS)
r0 = lambda s, st_=7539: TC[(s, st_)]["results"]
P["tc_tokens"] = "60"; P["eval_pos"] = "102,000"
if have_t:
    nm = [[ly["nmse"] for ly in r0(s)["layers"]] for s in SEEDS]
    P["nmse_mean"] = rng([st.mean(v) for v in nm])
    lo = [min(v) for v in nm]; hi = [max(v) for v in nm]
    P["nmse_lo"] = rng(lo); P["nmse_hi"] = rng(hi)
    dead = [ly["dead"] for s in SEEDS for ly in r0(s)["layers"]]
    P["dead_min"] = f"{min(dead):,}"; P["dead_max"] = f"{max(dead):,}"
    P["ce_clean"] = rng([r0(s)["clean"]["ce"] for s in SEEDS])
    P["agr_floor"] = rng([r0(s)["all_mean"]["agree"] for s in SEEDS]); P["ce_floor"] = rng([r0(s)["all_mean"]["ce"] for s in SEEDS])
    sg = [x["agree"] for s in SEEDS for x in r0(s)["single"]]
    P["agr_single_min"] = f(min(sg)); P["agr_single_max"] = f(max(sg))
    P["agr_all"] = rng([r0(s)["all"]["agree"] for s in SEEDS]); P["ce_all"] = rng([r0(s)["all"]["ce"] for s in SEEDS])
    ckc = [r0(s)["facts_clean"]["country_known"] for s in SEEDS]; cka = [r0(s)["facts_all"]["country_known"] for s in SEEDS]
    P["town_heldout"] = rng([r0(s)["facts_clean"]["town"] for s in SEEDS]); P["ck_clean"] = rng(ckc); P["ck_all"] = rng(cka)
    P["v_ck"] = vshort("v_ck", V.paired(ckc, cka), "magpie's and the replacement's shares right")
    D["nmse"] = dict(t=nm); D["rep"] = dict(single=[[x["agree"] for x in r0(s)["single"]] for s in SEEDS], all=[r0(s)["all"]["agree"] for s in SEEDS],
                                          floor=[r0(s)["all_mean"]["agree"] for s in SEEDS], ck_clean=ckc, ck_all=cka)
if have_t and have_u:
    nu = [[ly["nmse"] for ly in r0(s, 0)["layers"]] for s in SEEDS]
    P["nmse_mean_u"] = rng([st.mean(v) for v in nu]); D["nmse"]["u"] = nu
    a, b = [st.mean(v) for v in nm], [st.mean(v) for v in nu]
    vr = V.paired(a, b)
    P["v_nmse"] = vshort("v_nmse", vr, "trained and untrained (mean over blocks)") + (
        ", and the wrong way round for a sign of meaning: untrained magpie's MLPs are the easier ones to copy, so a small error says nothing about whether the latents found anything" if vr["ok"] and vr["sign"] > 0 else "")

# ---- graphs over many prompts
G = {(s, st_): J(f"graphs_main_s{s}_st{st_}.json") for s in SEEDS for st_ in (7539, 0)}
gt = all(G[(s, 7539)] for s in SEEDS); gu = all(G[(s, 0)] for s in SEEDS)
def rows(s, st_, sets=("twohop", "known")): return [r for k in sets for r in G[(s, st_)]["sets"][k]]
def spear(pairs):
    """Spearman rank correlation (ties broken by order, as in analyze.py), in plain Python."""
    def rank(v):
        o = sorted(range(len(v)), key=lambda i: v[i]); r = [0] * len(v)
        for k, i in enumerate(o): r[i] = k
        return r
    ra, rb = rank([p[0] for p in pairs]), rank([p[1] for p in pairs]); n = len(ra); m = (n - 1) / 2
    num = sum((x - m) * (y - m) for x, y in zip(ra, rb)); den = sum((x - m) ** 2 for x in ra)
    return num / den
if gt:
    th = [st.mean(r["right"] for r in G[(s, 7539)]["sets"]["twohop"]) for s in SEEDS]
    vf = V.fixed(th, 0.125)
    P["v_th_chance"] = ("it counts" if vf["ok"] else "we cannot tell it") + " from chance, 0.125"
    LONG["v_thc"] = ("it counts" if vf["ok"] else "we cannot tell") + ": " + ", ".join(f(x, 3) for x in th) + " (seeds 0, 1, 2) against 0.125; each must lie beyond it by more than the seeds' spread, " + f(vf["spread"], 3)
    if gu:
        n_u = len(G[(0, 0)]["sets"]["twohop"])
        th60 = [st.mean(r["right"] for r in G[(s, 7539)]["sets"]["twohop"][:n_u]) for s in SEEDS]; thu = [st.mean(r["right"] for r in G[(s, 0)]["sets"]["twohop"]) for s in SEEDS]
        vp = V.paired(th60, thu); LONG["v_thu"] = vtext(vp, f"trained and untrained magpie's shares right on the same first {n_u} two-hop people")
        P["v_th_u"] = ("it counts" if vp["ok"] else "we cannot tell it") + f" from untrained magpie on the same {n_u} people"
    P["town_acc"] = rng([st.mean(r["right"] for r in G[(s, 7539)]["sets"]["town"]) for s in SEEDS])
    P["twohop_acc"] = rng([st.mean(r["right"] for r in G[(s, 7539)]["sets"]["twohop"]) for s in SEEDS])
    rs = {k: [st.mean(r["replacement"] for r in G[(s, 7539)]["sets"][k]) for s in SEEDS] for k in ("twohop", "known")}
    cs = {k: [st.mean(r["completeness"] for r in G[(s, 7539)]["sets"][k]) for s in SEEDS] for k in ("twohop", "known")}
    P["rs_known"] = rng(rs["known"]); P["rs_twohop"] = rng(rs["twohop"]); P["cs_known"] = rng(cs["known"]); P["cs_twohop"] = rng(cs["twohop"])
    rsa = [st.mean(r["replacement"] for r in rows(s, 7539)) for s in SEEDS]; csa = [st.mean(r["completeness"] for r in rows(s, 7539)) for s in SEEDS]
    P["rs_all"] = rng(rsa); P["cs_all"] = rng(csa); P["ea_err_share"] = rng([1 - x for x in rs["twohop"]])
    P["ea_err_all"] = f"{pct(1 - max(rsa))} to {pct(1 - min(rsa))}"
    P["kept_frac"] = pct(st.median(r["n_kept"] / r["n_lat"] for s in SEEDS for r in rows(s, 7539)))
    P["sumcheck_max"] = f"{max(max(r['sum_check'] for r in rows(s, 7539, ('twohop', 'known', 'town'))) for s in SEEDS):.0e}".replace("e-0", " &times; 10<sup>&minus;") + "</sup>"
    rho = [spear([iv[:2] for r in rows(s, 7539) for iv in r["interv"]]) for s in SEEDS]
    sign = [st.mean((iv[0] > 0) == (iv[1] > 0) for r in rows(s, 7539) for iv in r["interv"]) for s in SEEDS]
    P["val_rho"] = rng(rho); P["val_sign"] = pct(min(sign)) if pct(min(sign)) == pct(max(sign)) else f"{pct(min(sign))} to {pct(max(sign))}"
    def ka(s, set_, k): return st.mean(r[k] for r in G[(s, 7539)]["sets"][set_])
    for k, set_, key in (("ka_own_th", "twohop", "own_kept"), ("ka_ctrl_th", "twohop", "ctrl_kept"), ("ka_own_town", "town", "own_kept"), ("ka_ctrl_town", "town", "ctrl_kept")):
        v3 = [pct(ka(s, set_, key)) for s in SEEDS]
        P[k] = (v3[0] + " in each seed") if len(set(v3)) == 1 else " / ".join(v3) + " (seeds 0 / 1 / 2)"
    nlab = [len(G[(s, 7539)]["labelled_towns"]) for s in SEEDS]; nlabc = [len(G[(s, 7539)]["labelled_countries"]) for s in SEEDS]
    anylab = [st.mean(bool(r["labelled_kept"]) for r in rows(s, 7539, ("twohop",))) for s in SEEDS]
    P["lab_summary"] = (f"On the three seeds, {each(nlab, 0)} of the 48 towns and {each(nlabc, 0)} of the 8 countries have a latent somewhere that passes"
                        f" (seeds 0 / 1 / 2); the pruned graph of a two-hop question holds any labelled latent in {' / '.join(pct(x) for x in anylab)} of them.")
    from collections import Counter
    freq = []
    for s_ in SEEDS:
        c = Counter(l for r in G[(s_, 7539)]["sets"]["twohop"] for l in r["labelled_kept"]).most_common(1)
        if c and c[0][1] > len(G[(s_, 7539)]["sets"]["twohop"]) / 2: freq.append((s_, c[0][0], c[0][1], len(G[(s_, 7539)]["sets"]["twohop"])))
    P["oranth_note"] = ""
    if freq:
        s_, lab_, n_, N_ = freq[0]
        nm_ = lab_.split(' ', 1)[1]
        ans_n = sum(r["answer"] == nm_ for r in G[(s_, 7539)]["sets"]["twohop"])
        ans_k = sum(r["answer"] == nm_ for r in G[(s_, 7539)]["sets"]["twohop"] if lab_ in r["labelled_kept"])
        P["lab_summary"] += f" (Seed {s_}'s {pct(n_ / N_)} is mostly one \"{nm_}\" latent, kept on nearly every question whoever is asked about; check 3 in section 7.)"
        P["oranth_note"] = (f" In seed {s_}, a latent labelled \"{lab_.split(' ', 1)[1]}\" ({lab_.split(' ')[0]}) is in {n_} of the {N_} two-hop graphs, whoever the person is."
                             f" magpie answers {nm_} for {ans_k} of those {n_} ({ans_n} of all {N_}). So it is active on the question whoever is asked about, not on {nm_}; a label that passes on lesson 10's prompts can be wrong on these. Seed {s_}'s own-country share comes from this latent: kept for nearly everyone, it counts as \"own country\" for the {nm_} people.")
    ownc = [st.mean(r["ownc_kept"] for k in ("twohop", "known") for r in G[(s_, 7539)]["sets"][k]) for s_ in SEEDS]
    ctlc = [st.mean(r["ctrlc_kept"] for k in ("twohop", "known") for r in G[(s_, 7539)]["sets"][k]) for s_ in SEEDS]
    P["ka_ownc"] = " / ".join(pct(x) for x in ownc); P["ka_ctrlc"] = " / ".join(pct(x) for x in ctlc)
    P["v_kac"] = vshort("v_kac", V.paired(ownc, ctlc) if any(a != b for a, b in zip(ownc, ctlc)) else None, "the own-country and other-country shares")
    own = [ka(s, "twohop", "own_kept") for s in SEEDS]; ctl = [ka(s, "twohop", "ctrl_kept") for s in SEEDS]
    ownt = [ka(s, "town", "own_kept") for s in SEEDS]; ctlt = [ka(s, "town", "ctrl_kept") for s in SEEDS]
    vk = V.paired(ownt, ctlt) if any(x != y for x, y in zip(ownt, ctlt)) else None
    ownall = [st.mean(r["own_all"] for k in ("twohop", "town") for r in G[(s, 7539)]["sets"][k]) for s in SEEDS]
    P["ka_read"] = ("So the check finds no town in the middle of the two-hop computation: either magpie does not pass through one (it gets "
                    f"{P['twohop_acc']} of these right, which we cannot tell from chance, 0.125), or it does so with latents our transcoders did not isolate, or with latents that labels fitted on written town names cannot name (a two-hop question never writes the town); the graph alone cannot tell which."
                    + (" On the town questions, " + vtext(vk, "own-town and other-town shares") + "." if vk else
                       (" Even on the town questions, which magpie gets right, the own town's labelled latent is in no graph, and before pruning it is active in "
                        + (pct(ownall[0]) + " of them in each seed" if len(set(pct(x) for x in ownall)) == 1 else " / ".join(pct(x) for x in ownall) + " of them") + ": the latents that pass the test are not the ones magpie recalls a town with.")))
    D["val"] = {}
    vals = []
    for s in SEEDS:
        pts = [[round(iv[0], 3), round(iv[1], 3), 0 if k == "twohop" else 1] for k in ("twohop", "known") for i, r in enumerate(G[(s, 7539)]["sets"][k]) if i % 2 == 0 for iv in r["interv"]]
        D["val"][str(s)] = pts; vals += [abs(p[0]) for p in pts] + [abs(p[1]) for p in pts]
    vals.sort(); D["val_clip"] = float(-(-vals[int(0.98 * len(vals))] // 1))
    D["val_cap"] = {str(s): f"Seed {s}: rank correlation {f(rho[s])}; same sign in {pct(sign[s])} of cases." for s in SEEDS}
    P["val_cap0"] = D["val_cap"]["0"]
if gt and gu:
    rsu = [st.mean(r["replacement"] for r in rows(s, 0)) for s in SEEDS]; csu = [st.mean(r["completeness"] for r in rows(s, 0)) for s in SEEDS]
    P["rs_u"] = rng(rsu); P["cs_u"] = rng(csu)
    vc2 = V.paired(csa, csu); P["v_cs"] = vshort("v_cs", vc2, "the trained and untrained completeness scores")
    P["n_u"] = str(len(G[(0, 0)]["sets"]["twohop"]))
    vr2 = V.paired(rsa, rsu)
    P["v_rs"] = vshort("v_rs", vr2, "the trained and untrained replacement scores") + (
        (", and the control scores higher" if vr2["ok"] and vr2["sign"] < 0 else ": the control scores about as high, within the seeds' spread") +
        ". The scores measure how well the transcoders copy, not whether the graph found meaning" if not (vr2["ok"] and vr2["sign"] > 0) else "")
    rhou = [spear([iv[:2] for r in rows(s, 0) for iv in r["interv"]]) for s in SEEDS]
    P["val_rho_u"] = rng(rhou); vv = V.paired(rho, rhou); P["v_val"] = vshort("v_val", vv, "the trained and untrained correlations")
    if vv["ok"] and vv["sign"] > 0:
        P["val_read"] = "The graph's predictions carry over to trained magpie better than to the control; still, a correlation near a half means the size of one latent's effect should not be read off the graph, only roughly its direction and rank."
        P["val_vs_u"] = "better than on untrained magpie"
    else:
        P["val_read"] = ("Untrained magpie does at least as well, so check 2 shows how far the drawing can be trusted (roughly, in direction and rank), not whether it is meaningful; we suspect, without a run to show it, that it mostly reflects how little attention and the norms move.")
        P["val_vs_u"] = "no better than on untrained magpie"
    D["val"]["u"] = [[round(iv[0], 3), round(iv[1], 3), 0 if k == "twohop" else 1] for k in ("twohop", "known") for r in G[(0, 0)]["sets"][k] for iv in r["interv"]]
    sgu = st.mean((iv[0] > 0) == (iv[1] > 0) for r in rows(0, 0) for iv in r["interv"])
    D["val_cap"]["u"] = f"Untrained magpie, seed 0: rank correlation {f(rhou[0])}; same sign in {pct(sgu)} of cases."

# ---- the name swap
SW = {s: J(f"swap_main_s{s}_st7539.json") for s in SEEDS}
if all(SW.values()):
    mv = [st.mean(r["moved"] for r in SW[s]["sets"]["other"]) for s in SEEDS]
    P["sw_moved"] = (" / ".join(pct(x) for x in mv) + " of the pairs") if max(mv) > 0 else "none of the pairs"
    P["sw_real"] = rng([st.median(r["dld_real"] for r in SW[s]["sets"]["other"]) for s in SEEDS])
    P["sw_graph"] = rng([st.median(r["dld_graph"] for r in SW[s]["sets"]["other"]) for s in SEEDS])
    kp = [st.mean(r["kept"] for r in SW[s]["sets"]["same"]) for s in SEEDS]
    P["sw_same_kept"] = " / ".join(pct(x) for x in kp) + " of pairs"
    third = [1 - st.mean(r["kept"] for r in SW[s]["sets"]["other"]) - st.mean(r["moved"] for r in SW[s]["sets"]["other"]) for s in SEEDS]
    P["sw_third"] = " / ".join(pct(x) for x in third)
    pr = [st.median(r["dld_real"] / r["dld_graph"] for r in SW[s]["sets"]["other"] if r["dld_graph"] > 0) for s in SEEDS]
    P["sw_ratio"] = " / ".join(f(x) for x in pr)
    gm = [st.median(r["dld_graph"] for r in SW[s]["sets"]["other"]) for s in SEEDS]; rm = [st.median(r["dld_real"] for r in SW[s]["sets"]["other"]) for s in SEEDS]
    OS = {s_: SW[s_]["sets"]["other"] for s_ in SEEDS}
    ld0 = [st.median(r["ld0"] for r in OS[s_]) for s_ in SEEDS]
    fr = [st.mean(r["ld0"] + r["dld_real"] > 0 for r in OS[s_]) for s_ in SEEDS]; fg = [st.mean(r["ld0"] + r["dld_graph"] > 0 for r in OS[s_]) for s_ in SEEDS]
    P["sw_ld0"] = rng([-x for x in ld0]); P["sw_flip_real"] = " / ".join(pct(x) for x in fr); P["sw_flip_graph"] = " / ".join(pct(x) for x in fg)
    ko = [st.mean(r["kept"] for r in OS[s_]) for s_ in SEEDS]
    P["sw_left"] = " / ".join(pct(1 - x) for x in ko); P["sw_same_left"] = " / ".join(pct(1 - x) for x in kp)
    vsw = V.paired([1 - x for x in ko], [1 - x for x in kp]); LONG["v_sw"] = vtext(vsw, "the shares of answers that left the person's country, swap against same-country control")
    P["v_sw"] = vshort("v_sw", vsw, "the two swaps")
    trs = "".join(f"<tr><td>{s_}</td><td>{f(-ld0[k])}</td><td>{f(rm[k])}</td><td>{f(gm[k])}</td><td>{f(pr[k])}</td><td>{pct(fr[k])}</td><td>{pct(fg[k])}</td></tr>" for k, s_ in enumerate(SEEDS))
    P["sw_table"] = ('<div class="tw"><table><thead><tr><th>Seed</th><th>Gap before (own ahead)</th><th>Real push</th><th>Graph\'s push</th><th>Real / graph (median per pair)</th><th>First piece flips, real</th><th>Flips, graph</th></tr></thead><tbody>' + trs + "</tbody></table></div>")
    P["sw_read"] = ("So the name's latents carry most of who the person is: swapped, they take the answer away from the person's country in " + P["sw_left"] + " of pairs, against " + P["sw_same_left"] + " when the donor shares the country; verdict: " + P["v_sw"] + ". "
                    "The graph got the direction of the push right and its size too small: it predicts the first piece flips in only " + P["sw_flip_graph"] + " of pairs, where the real first piece flips in " + P["sw_flip_real"] + ".")

# ---- the worked graphs
W = J("main_country_main_s0_p3.json"); HB = J("main_country_main_s0_p5.json")
def heat(g):
    N = g["nodes"]; T = len(g["tokens"]); keep = set(g["keep"])
    lat = [[0.0] * T for _ in range(6)]; n = [[0] * T for _ in range(6)]; err = [[0.0] * T for _ in range(6)]; emb = [0.0] * T
    for i, x in enumerate(N):
        if x["k"] == "lat" and i in keep: lat[x["l"]][x["p"]] += x["inf"]; n[x["l"]][x["p"]] += 1
        elif x["k"] == "err": err[x["l"]][x["p"]] += x["inf"]
        elif x["k"] == "emb": emb[x["p"]] += x["inf"]
    rd = lambda v: [round(y, 5) for y in v]
    return dict(tok=g["tokens"], lat=[rd(r) for r in lat], n=n, err=[rd(r) for r in err], emb=rd(emb)), lat
def where(g, lat, name):
    toks = g["tokens"]; T = len(toks)
    pre = 6  # [start, Q, :, Wh, ich, country, does] -> the name starts at index 7
    nm = [p for p in range(7, T) if p < T - 5]
    tot = sum(map(sum, lat)); a = sum(lat[b][p] for b in range(6) for p in nm); c = sum(lat[b][T - 1] for b in range(6))
    b1 = sum(lat[0][p] for p in nm)
    return a / tot, c / tot, b1 / a
if W:
    P["wade_p"] = f(W["top5"][0][1]); P["main_exact"] = f"{W['exact']:.0e}".replace("e-0", " &times; 10<sup>&minus;") + "</sup>"
    N = W["nodes"]; w = W["worked"]; tk = lambda p: W["tokens"][p].replace("\u0120", " ")
    P["we_src_i"] = f"{N[w['src']]['i']:,}"; P["we_tgt_i"] = f"{N[w['tgt']]['i']:,}"; P["we_src_a"] = f(w["src_act"]); P["we_tgt_pre"] = f(w["tgt_pre"])
    P["we_edge"] = f(w["edge"]); P["we_in"] = f(w["tgt_in_edges"], 3); P["we_bias"] = f(-w["tgt_bias"], 3); P["we_tgt_pre3"] = f(w["tgt_pre"], 3); P["we_direct"] = f(w["direct"])
    P["we_total_repl"] = f(w["total_repl"]); P["we_real"] = f(w["total_real"]); P["we_ratio"] = f(-w["edge"] / w["total_real"])
    P["wg_nlat"] = f"{W['n_lat']:,}"; P["wg_nkept"] = f"{W['n_kept']:,}"; P["wg_nerr"] = f"{W['n_err']:,}"; P["wg_nemb"] = f"{W['n_emb']:,}"
    P["wg_edges"] = f"{W['n_edges_all']:,}"; P["wg_ekept"] = f"{W['n_edges_kept']:,}"; P["wg_rs"] = f(W["replacement"]); P["wg_cs"] = f(W["completeness"])
    def nl(i):
        x = N[i]
        if x["k"] == "lat": return f"latent {x['i']}, block {x['l'] + 1}"
        if x["k"] == "err": return f"error, block {x['l'] + 1}, \"{tk(x['p']).strip() or 'start'}\"".replace('"<|endoftext|>"', "start")
        return f"embedding \"{tk(x['p']).strip()}\""
    bars = [dict(lab=nl(i), k=N[i]["k"], v=round(v, 4)) for i, v in w["tgt_in_top"][:6]]
    D["edge"] = dict(bars=bars, rest=round(w["tgt_in_edges"] - sum(b["v"] for b in bars), 4), bias=w["tgt_bias"], pre=w["tgt_pre"])
    hw, lw = heat(W); D["heat"] = dict(wade=hw)
    a, c, b1 = where(W, lw, "Wade")
    WI = J("worked_inf.json")
    if WI:
        P["wi_src"] = f"latent {WI['src']['idx']:,} of block {WI['src']['block']}"; P["wi_mid"] = f"latent {WI['mid']['idx']:,} of block {WI['mid']['block']}"
        P["wi_zs"] = f(WI["A_zs"], 3); P["wi_ts"] = f(WI["A_ts"], 3); P["wi_zt"] = f(WI["A_zt"], 3); P["wi_via"] = f(WI["via_t"], 4)
        P["wi_two"] = f(WI["two_step_sum"], 3); P["wi_n2"] = str(WI["n_two_step"]); P["wi_inf"] = f(WI["inf_s"], 3)
        P["wi_e0"] = pct(WI["err0"]["inf_share"]); P["wi_share"] = pct(WI["inf_s_share"], 1) if False else f"{100 * WI['inf_s_share']:.1f}%"
    P["wg_where"] = (f"{pct(a)} of the kept latents' influence sits at the pieces of the name ({pct(b1)} of that in block 1), and {pct(c)} at the last position, \":\", where the answer is written; "
                     "among the other nodes, the embeddings of the name's pieces stand out, and so does the error node of block 1 at the first position, the largest of the error nodes (" + P.get("wi_e0", "PENDING") + " of all influence): no latent is taken at the first position, so the whole MLP output there is error, and every later position's attention can read it.")
    P["heat_cap_wade"] = hw_cap = f"Wade Vesrow's question (known half): {W['n_kept']} kept latents; {pct(a)} of their influence at the name's pieces, {pct(c)} at the last position."
    hw["cap"] = hw_cap
if HB:
    hh, lh = heat(HB); a, c, _ = where(HB, lh, "Herbert"); D.setdefault("heat", {})["herb"] = hh
    hh["cap"] = f"Herbert Graane's question (two-hop half), which seed 0 answers wrongly: {HB['n_kept']} kept latents; {pct(a)} of their influence at the name's pieces, {pct(c)} at the last position. " + ("No latent of the graph passes the test for any town or country." if not any(x.get("lab") for x in HB["nodes"]) else "Labelled latents: " + ", ".join(sorted(set(" ".join(l) if isinstance(l, list) else str(l) for x in HB["nodes"] for l in (x.get("lab") or [])))) + ".")
    P["herb_ans"] = "Durmond, the wrong country" if HB["top5"][0][0].replace("\u0120", "").strip() == "D" else HB["top5"][0][0]
    P["herb_p"] = f(HB["top5"][0][1])

# ---- Qwen3
Q = J("qwen_graph.json"); QC = J("qwen_check.json")
if Q:
    P["q_p"] = f(Q["top"][0][2]); P["q_exact"] = f"{Q['exact_max_diff']:.0e}".replace("e-0", " &times; 10<sup>&minus;") + "</sup>"
    P["q_sum"] = f"{Q['sum_check']:.0e}".replace("e-0", " &times; 10<sup>&minus;") + "</sup>"
    P["q_nlat"] = f"{Q['n_lat']:,}"; P["q_nerr"] = f"{Q['n_err']:,}"; P["q_nemb"] = f"{Q['n_emb']:,}"; P["q_kept"] = f"{Q['n_lat_kept']:,}"
    if gt:
        mx = max(1 - r["replacement"] for s in SEEDS for r in rows(s, 7539, ("twohop", "known", "town")))
        P["q_vs_magpie"] = (f"more than in any single magpie graph (at most {pct(mx)} there; the seeds' averages are " + P.get("ea_err_all", "") + ")" if Q["err_share_inf"] > mx else f"against at most {pct(mx)} in a magpie graph")
    P["q_rs"] = f(Q["replacement"]); P["q_cs"] = f(Q["completeness"]); P["q_err"] = pct(Q["err_share_inf"])
    l0 = [st.mean(x["L0"][1:]) for x in Q["layers"]]; nms = [st.mean(x["nmse_pos"][1:]) for x in Q["layers"]]
    P["q_l0_min"] = f(min(l0), 1); P["q_l0_max"] = f(max(l0), 1); P["q_nmse_min"] = f(min(nms)); P["q_nmse_max"] = f(max(nms)); P["q_secs"] = str(Q["seconds"])
    T = len(Q["tokens"]); bands = [f"layers {4 * b + 1}&ndash;{4 * b + 4}" for b in range(7)]
    inf = [[0.0] * T for _ in range(7)]; n = [[0] * T for _ in range(7)]
    for k in Q["kept"]: inf[k["layer"] // 4][k["pos"]] += k["inf"]; n[k["layer"] // 4][k["pos"]] += 1
    D["qwen"] = dict(tok=Q["tokens"], bands=bands, inf=[[round(v, 5) for v in r] for r in inf], n=n)
    totk = sum(k["inf"] for k in Q["kept"]); lastk = sum(k["inf"] for k in Q["kept"] if k["pos"] == T - 1)
    late = sum(k["inf"] for k in Q["kept"] if k["pos"] == T - 1 and k["layer"] >= 19)
    P["q_last"] = pct(lastk / totk); P["q_last_late"] = pct(late / lastk)
if QC:
    P["q_fr_n"] = str(len(QC["group"])); P["q_fr_distinct"] = str(len(set((g[0], g[2]) for g in QC["group"])))
    P["q_fr_last"] = str(sum(1 for g in QC["group"] if g[1] == len(Q["tokens"]) - 1)); P["q_fr_prev"] = str(sum(1 for g in QC["group"] if g[1] == len(Q["tokens"]) - 2))
    P["q_fr_layers"] = f"{min(g[0] for g in QC['group']) + 1} to {max(g[0] for g in QC['group']) + 1}"; P["q_rm_euro"] = f(QC["removed"]["p_euro"]); P["q_fr0"] = f(QC["clean"]["p_french"], 3)
    P["q_fr1"] = f(QC["removed"]["p_french"], 4); P["q_frc"] = f(QC["control_removed"]["p_french"], 3)

# ---- Advanced table and the verdict aside
if have_t and gt:
    rowsA = [("normalised MSE, mean over blocks", [st.mean(ly["nmse"] for ly in r0(s)["layers"]) for s in SEEDS]),
             ("the same, untrained", [st.mean(ly["nmse"] for ly in r0(s, 0)["layers"]) for s in SEEDS] if have_u else None),
             ("next-token agreement, all six replaced", [r0(s)["all"]["agree"] for s in SEEDS]),
             ("CE clean / all replaced", None),
             ("known country right, clean", [r0(s)["facts_clean"]["country_known"] for s in SEEDS]),
             ("known country right, all replaced", [r0(s)["facts_all"]["country_known"] for s in SEEDS]),
             ("two-hop country right, clean", [r0(s)["facts_clean"]["country_twohop"] for s in SEEDS]),
             ("replacement score (both halves)", rsa), ("completeness score (both halves)", csa),
             ("replacement score, untrained", rsu if gu else None),
             ("top-10 latents: rank correlation, graph against real", rho), ("the same, untrained", rhou if gu else None),
             ("active latents per graph, median", [st.median(r["n_lat"] for r in rows(s, 7539)) for s in SEEDS])]
    tr = "".join(f"<tr><td>{k}</td>" + "".join(f'<td class="n">{f(x, 0 if "median" in k else 3)}</td>' for x in v) + "</tr>" for k, v in rowsA if v)
    tr += "<tr><td>CE clean / all replaced</td>" + "".join(f'<td class="n">{f(r0(s)["clean"]["ce"], 3)} / {f(r0(s)["all"]["ce"], 3)}</td>' for s in SEEDS) + "</tr>"
    P["adv_table"] = '</p><div class="tw"><table class="it12-t"><thead><tr><th>Measure</th><th class="n">seed 0</th><th class="n">seed 1</th><th class="n">seed 2</th></tr></thead><tbody>' + tr + "</tbody></table></div><p>"
parts = []
for key, lab in (("v_nmse", "Transcoder error, trained against untrained magpie (section 1)"), ("v_ck", "Known countries, magpie against the replacement model (section 3)"),
                 ("v_thc", "Two-hop answers against chance (opening; fixed-number form, not paired)"), ("v_thu", "Two-hop answers, trained against untrained magpie (opening)"), ("v_rs", "Replacement score, trained against untrained (section 6)"), ("v_cs", "Completeness score, trained against untrained (section 6)"), ("v_sw", "Name swap against the same-country control (section 7, check 4)"), ("v_kac", "Own country against another country in the graphs (section 7, check 3)"), ("v_val", "Graph against real, trained against untrained (section 7)")):
    if key == "v_thc" and key in LONG: parts.append(f"<b>{lab}</b>: {LONG[key]}."); continue
    if key in LONG: parts.append(f"<b>{lab}</b>, paired by seed (lesson 1's rule: every per-seed difference on one side of 0 and beyond it by more than the differences' range): {LONG[key]}.")
P["verdict_aside"] = " ".join(parts) + """ Values are computed unrounded; a pass by less than 5% of the spread would be marked narrow. The rule is lesson 1's (<a href="https://app.notion.com/p/4495c17b0d0d81e99c45cb6c7116b00e" target="_blank" rel="noopener noreferrer">What counts as an explanation: when is a story about a model true?</a>)."""

import re
need = set()
for fn in os.listdir(os.path.join(H, "..", "parts")):
    if fn.endswith(".html"): need |= set(re.findall(r"@@(\w+)@@", open(os.path.join(H, "..", "parts", fn)).read()))
for k in need - set(P): P[k] = "PENDING"
pend = sorted(k for k, v in P.items() if "PENDING" in str(v))
json.dump(P, open(os.path.join(O, "prose.json"), "w"), indent=1, ensure_ascii=False)
open(os.path.join(H, "..", "parts", "22_js_it12_data.js"), "w").write("// written by src/l12/make_l12_data.py from src/l12/out/*.json; do not edit by hand\nwindow.IT12D=" + json.dumps(D, separators=(",", ":"), ensure_ascii=False) + ";\n")
print("keys", len(P), "pending", len(pend), pend[:40])
