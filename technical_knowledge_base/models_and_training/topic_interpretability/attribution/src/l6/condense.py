"""condense.py: lesson 6's numbers from the raw runs (~/kb_data/interp/l6/s<k>.pt, u<k>.pt, ig_s<k>.json) into
out/l6_summary.json (small). Shares are of the logit difference LD, as lesson 5: share = effect / (LD_clean - LD_corrupted),
signed so that positive means the node matters (restored in denoising, lost in noising). "Nodes" below are every head's
output and every block's feed-forward output at every prompt position (36 + 6 per position).
Per seed and direction:
  r_pair      Pearson correlation of exact share and AtP estimate over the nodes of one pair: median and quartiles over pairs
  top10       of the 10 nodes with the largest |exact share| in a pair, how many are among AtP's 10 largest |estimate| (mean)
  verify      patches needed, going down AtP's list, until all 10 largest true nodes have been patched (median over pairs)
  miss        a node with |exact share| >= 0.1 whose estimate (same sign) is under half of it; mean count per pair, and
              where they are (block, head or feed-forward, column)
  err_<v>     mean over pairs of sum over nodes of |exact - estimate| (shares), in the real model (v = none) and in the
              model with every attention pattern (p), every LayerNorm scale (l), or both (pl) held at the target run's values
  mean map    exact and estimate averaged over pairs in lesson 5's 9 columns (heads [6, 9, 6], feed-forward [6, 9])
Also: the q and k nodes (plain AtP against AtP*'s QK fix), GradDrop, the stream (lesson 5's map), the probability metric,
the page pair's nodes, the untrained control (raw LD, nats), integrated gradients (completeness and the page pair's tokens)."""
import json, os, statistics as st, sys
import torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import COLS, colmap, ld, shares, to_cols  # noqa: E402
BIG = os.path.expanduser("~/kb_data/interp/l6")
L, H = 6, 6


def r(a, b):
    a, b = a.flatten().double(), b.flatten().double()
    if a.std() == 0 or b.std() == 0: return float("nan")
    return float(torch.corrcoef(torch.stack([a, b]))[0, 1])


def q3(xs): xs = sorted(xs); return [round(x, 3) for x in st.quantiles(xs, n=4)]


def sh(row, dn, key, exact):
    R = row[dn]; b = float(ld(R["base"])); tot = float(ld(row["clean"]) - ld(row["corr"])); sg = 1.0 if dn == "denoise" else -1.0
    return sg * (ld(R[key]) - (b if exact else 0.0)) / tot


def node_label(i, nz, n, nm, zshape):
    cm = colmap(n, nm)
    if i < nz:
        l, t, h = [int(v) for v in torch.unravel_index(torch.tensor(i), zshape)]
        return f"head {l + 1}.{h + 1}", cm[t]
    l, t = [int(v) for v in torch.unravel_index(torch.tensor(i - nz), (L, n))]
    return f"feed-forward {l + 1}", cm[t]


def seed_summary(raw, qk=None):
    res = raw["res"]; S = dict(n_pairs=len(res), qk_rerun=qk is not None)
    if qk is not None:                       # the QK fix rerun (run_qk.sh): every query row counted (eq. 10)
        Q = {x["c"]: x for x in qk}
        for row in res:
            for dn in ("denoise", "noise"):
                row[dn]["qkfix_q"] = Q[row["c"]][dn]["qkfix_q"]; row[dn]["qkfix_k"] = Q[row["c"]][dn]["qkfix_k"]
    for dn in ("denoise", "noise"):
        D = {}; rs, top, ver, nmiss = [], [], [], []; where = {}; err = {v: [] for v in ("", "p", "l", "pl")}
        mz_ex = torch.zeros(L, 9, H); mz_es = torch.zeros(L, 9, H); mm_ex = torch.zeros(L, 9); mm_es = torch.zeros(L, 9)
        mr_ex = torch.zeros(L + 1, 9); mr_es = torch.zeros(L + 1, 9)
        qk = {g: dict(r_atp=[], r_fix=[], miss_atp=[], miss_fix=[]) for g in ("q", "k")}
        gd_miss = []; gd_top = []; gd_ver = []; rel = {v: [] for v in ("", "p", "l", "pl")}; tot_abs = {v: [] for v in ("", "p", "l", "pl")}; p_abs_ex = []; p_abs_es = []; r_resid = []; r_v = []
        mlp6of = dict(ex=[], es=[], esl=[], exl=[]); mlp1name = dict(ex=[], es=[]); miss_mlp1 = 0
        for row in res:
            n, nm = row["n"], row["nm"]
            ez, sz = shares(row, dn, "z"); em, sm = shares(row, dn, "mlp")
            ex = torch.cat([ez.flatten(), em.flatten()]); es = torch.cat([sz.flatten(), sm.flatten()])
            rs.append(r(ex, es))
            t10 = ex.abs().topk(10).indices; order = es.abs().argsort(descending=True)
            top.append(len(set(t10.tolist()) & set(order[:10].tolist())))
            rank = {int(i): k for k, i in enumerate(order)}; ver.append(max(rank[int(i)] for i in t10) + 1)
            m = (ex.abs() >= 0.1) & ((es * ex.sign()) < 0.5 * ex.abs()); nmiss.append(int(m.sum()))
            for i in m.nonzero().flatten().tolist():
                lab, col = node_label(i, ez.numel(), n, nm, ez.shape); k = f"{lab} | {COLS[col]}"; where[k] = where.get(k, 0) + 1
                if lab == "feed-forward 1" and col in (1, 2, 3): miss_mlp1 += 1
            for v in err:
                if v == "": e2 = ex; s2 = es
                else:
                    e2 = torch.cat([sh(row, dn, f"exact{v}_z", True).flatten(), sh(row, dn, f"exact{v}_mlp", True).flatten()])
                    s2 = torch.cat([sh(row, dn, f"atp{v}_z", False).flatten(), sh(row, dn, f"atp{v}_mlp", False).flatten()])
                err[v].append(float((e2 - s2).abs().sum())); tot_abs[v].append(float(e2.abs().sum()))
                rel[v].append(float((e2 - s2).abs().sum() / e2.abs().sum()))
            mz_ex += to_cols(ez, n, nm); mz_es += to_cols(sz, n, nm); mm_ex += to_cols(em, n, nm); mm_es += to_cols(sm, n, nm)
            erz, srz = shares(row, dn, "resid"); mr_ex += to_cols(erz, n, nm); mr_es += to_cols(srz, n, nm); r_resid.append(r(erz, srz))
            ev, sv = shares(row, dn, "v"); r_v.append(r(ev, sv))
            for g in ("q", "k"):
                e_, a_ = shares(row, dn, g); _, f_ = shares(row, dn, g, "qkfix")
                qk[g]["r_atp"].append(r(e_, a_)); qk[g]["r_fix"].append(r(e_, f_))
                big = e_.abs() >= 0.1
                qk[g]["miss_atp"].append(int((big & ((a_ * e_.sign()) < 0.5 * e_.abs())).sum()))
                qk[g]["miss_fix"].append(int((big & ((f_ * e_.sign()) < 0.5 * e_.abs())).sum()))
            # GradDrop magnitude: L/(L-1) x mean over dropped blocks of |estimate|
            gdz = torch.stack([sh(row, dn, f"gd{l}_z", False) for l in range(L)]).abs().mean(0) * L / (L - 1)
            gdm = torch.stack([sh(row, dn, f"gd{l}_mlp", False) for l in range(L)]).abs().mean(0) * L / (L - 1)
            gd = torch.cat([gdz.flatten(), gdm.flatten()])
            gd_miss.append(int(((ex.abs() >= 0.1) & (gd < 0.5 * ex.abs())).sum()))
            # GradDrop judged as the paper judges it: as an ordering for verification (top-10 overlap, patches to cover the top 10)
            og = gd.argsort(descending=True); gd_top.append(len(set(t10.tolist()) & set(og[:10].tolist())))
            rk = {int(i): k for k, i in enumerate(og)}; gd_ver.append(max(rk[int(i)] for i in t10) + 1)
            # the probability metric: P = exp(lc); exact change against the first-order estimate P_target * d(lc)
            R = row[dn]; pb = float(R["base"][0].exp())
            pex = torch.cat([(R["exact_z"][..., 0].exp() - pb).flatten(), (R["exact_mlp"][..., 0].exp() - pb).flatten()])
            pes = torch.cat([(pb * R["atp_z"][..., 0]).flatten(), (pb * R["atp_mlp"][..., 0]).flatten()])
            p_abs_ex.append(float(pex.abs().max())); p_abs_es.append(float(pes.abs().max()))
            mlp6of["ex"].append(float(em[5, n - 1])); mlp6of["es"].append(float(sm[5, n - 1]))
            mlp6of["exl"].append(float(sh(row, dn, "exactl_mlp", True)[5, n - 1])); mlp6of["esl"].append(float(sh(row, dn, "atpl_mlp", False)[5, n - 1]))
            mlp1name["ex"].append(float(em[0, 1:1 + nm].sum())); mlp1name["es"].append(float(sm[0, 1:1 + nm].sum()))
        N = len(res)
        D["r_pair_median"] = round(st.median(rs), 3); D["r_pair_q"] = q3(rs)
        D["top10_mean"] = round(st.mean(top), 2); D["verify_median"] = st.median(ver); D["verify_mean"] = round(st.mean(ver), 1)
        D["miss_per_pair"] = round(st.mean(nmiss), 2); D["miss_total"] = sum(nmiss); D["miss_mlp1_name"] = miss_mlp1
        D["miss_where"] = sorted(where.items(), key=lambda x: -x[1])[:10]
        for v in err: D["err_" + (v or "none")] = round(st.mean(err[v]), 3)
        D["mean_z_exact"] = (mz_ex / N).tolist(); D["mean_z_atp"] = (mz_es / N).tolist()
        D["mean_mlp_exact"] = (mm_ex / N).tolist(); D["mean_mlp_atp"] = (mm_es / N).tolist()
        D["mean_resid_exact"] = (mr_ex / N).tolist(); D["mean_resid_atp"] = (mr_es / N).tolist()
        D["r_mean_map"] = r(torch.cat([mz_ex.flatten(), mm_ex.flatten()]), torch.cat([mz_es.flatten(), mm_es.flatten()]))
        D["r_resid_median"] = round(st.median(r_resid), 3); D["r_v_median"] = round(st.median(r_v), 3)
        for g in ("q", "k"):
            D[f"{g}_r_atp"] = round(st.median(qk[g]["r_atp"]), 3); D[f"{g}_r_fix"] = round(st.median(qk[g]["r_fix"]), 3)
            D[f"{g}_miss_atp"] = round(st.mean(qk[g]["miss_atp"]), 2); D[f"{g}_miss_fix"] = round(st.mean(qk[g]["miss_fix"]), 2)
        D["gd_miss_per_pair"] = round(st.mean(gd_miss), 2)
        D["gd_top10_mean"] = round(st.mean(gd_top), 2); D["gd_verify_median"] = st.median(gd_ver)
        D["gd_verify_diff_median"] = st.median([a - b for a, b in zip(ver, gd_ver)])
        for v in rel: D["rel_" + (v or "none")] = round(st.mean(rel[v]), 3); D["abs_" + (v or "none")] = round(st.mean(tot_abs[v]), 3)
        D["p_max_exact_median"] = round(st.median(p_abs_ex), 4); D["p_max_est_median"] = round(st.median(p_abs_es), 5)
        for k_, v_ in mlp6of.items(): D["mlp6of_" + k_] = round(st.mean(v_), 3)
        for k_, v_ in mlp1name.items(): D["mlp1name_" + k_] = round(st.mean(v_), 3)
        S[dn] = D
    # the page pair (Wade Vesrow, Madge Taffiss)
    row = [x for x in res if x["c"] == 3][0]; P = dict(total=round(float(ld(row["clean"]) - ld(row["corr"])), 3),
                                                      ld_clean=round(float(ld(row["clean"])), 3), ld_corr=round(float(ld(row["corr"])), 3))
    for dn in ("denoise", "noise"):
        ez, sz = shares(row, dn, "z"); em, sm = shares(row, dn, "mlp")
        P[dn] = dict(z_exact=ez.tolist(), z_atp=sz.tolist(), mlp_exact=em.tolist(), mlp_atp=sm.tolist(),
                     r=round(r(torch.cat([ez.flatten(), em.flatten()]), torch.cat([sz.flatten(), sm.flatten()])), 3))
        i = int(ez.flatten().abs().argmax()); l, t, h = [int(v) for v in torch.unravel_index(torch.tensor(i), ez.shape)]
        P[dn]["top_head"] = dict(block=l + 1, head=h + 1, pos=t, exact=round(float(ez[l, t, h]), 3), atp=round(float(sz[l, t, h]), 3))
    S["page"] = P
    return S


def untrained(raw):
    out = dict(n_pairs=len(raw["res"]))
    tot = [float(ld(x["clean"]) - ld(x["corr"])) for x in raw["res"]]
    out["total_ld"] = [round(min(tot), 3), round(max(tot), 3)]
    for dn in ("denoise", "noise"):
        mex, mes = [], []
        for x in raw["res"]:
            R = x[dn]; b = float(ld(R["base"]))
            e = torch.cat([(ld(R["exact_z"]) - b).flatten(), (ld(R["exact_mlp"]) - b).flatten()])
            a = torch.cat([ld(R["atp_z"]).flatten(), ld(R["atp_mlp"]).flatten()])
            mex.append(float(e.abs().max())); mes.append(float(a.abs().max()))
        out[dn] = dict(max_exact_nats=round(max(mex), 4), max_atp_nats=round(max(mes), 4))
    return out


def trained_nats(raw):
    """the largest single-node effect in nats (trained), for the untrained comparison, first 30 pairs as the control"""
    out = {}
    for dn in ("denoise", "noise"):
        m = []
        for x in raw["res"][:30]:
            R = x[dn]; b = float(ld(R["base"]))
            e = torch.cat([(ld(R["exact_z"]) - b).flatten(), (ld(R["exact_mlp"]) - b).flatten()]); m.append(float(e.abs().max()))
        out[dn] = round(min(m), 3)
    tot = [float(ld(x["clean"]) - ld(x["corr"])) for x in raw["res"][:30]]
    out["total_ld"] = [round(min(tot), 3), round(max(tot), 3)]
    return out


def ig_summary(d):
    steps = [str(s) for s in d["steps"]]; out = {}
    for b in ("partner", "zero", "zeroname"):
        gaps = {s: [] for s in steps}; name_frac = []; top_other = {}
        for x in d["res"]:
            tot = x["Fx"] - x[b]["Fb"]
            for s in steps: gaps[s].append(abs(sum(x[b]["attr"][s]) - tot) / max(abs(tot), 1e-9))
            a = x[b]["attr"]["300"]; nm = x["nm"]; cm = colmap(x["n"], nm)
            tabs = sum(abs(v) for v in a); name_frac.append(sum(abs(v) for v in a[1:1 + nm]) / tabs if tabs else 0)
            big = max(range(len(a)), key=lambda i: abs(a[i])); top_other[COLS[cm[big]]] = top_other.get(COLS[cm[big]], 0) + 1
        out[b] = dict(gap_median={s: round(st.median(gaps[s]), 4) for s in steps}, gap_q3={s: round(st.quantiles(gaps[s], n=4)[2], 4) for s in steps},
                      name_share_median=round(st.median(name_frac), 3), top_token_column=sorted(top_other.items(), key=lambda x: -x[1]))
    page = [x for x in d["res"] if x["c"] == 3][0]
    out["page"] = {b: dict(Fb=round(page[b]["Fb"], 3), attr={s: page[b]["attr"][s] for s in steps}) for b in ("partner", "zero", "zeroname")}
    out["page"]["Fx"] = round(page["Fx"], 3); out["n_pairs"] = len(d["res"])
    return out


if __name__ == "__main__":
    out = dict(seeds={}, untrained={}, trained_first30={}, ig={})
    for s in (0, 1, 2):
        p = f"{BIG}/s{s}.pt"
        if os.path.exists(p):
            raw = torch.load(p)
            if not raw.get("complete"):
                print("INCOMPLETE", p); continue
            qp = f"{BIG}/s{s}_qk.pt"; qk = torch.load(qp) if os.path.exists(qp) else None
            if qk is not None and not qk.get("complete"): print("QK rerun incomplete", qp); qk = None
            out["seeds"][str(s)] = seed_summary(raw, qk["res"] if qk else None); out["trained_first30"][str(s)] = trained_nats(raw)
        p = f"{BIG}/u{s}.pt"
        if os.path.exists(p): out["untrained"][str(s)] = untrained(torch.load(p))
        p = f"{BIG}/ig_s{s}.json"
        if os.path.exists(p): out["ig"][str(s)] = ig_summary(json.load(open(p)))
    json.dump(out, open(os.path.join(HERE, "out", "l6_summary.json"), "w"))
    for s, S in out["seeds"].items():
        for dn in ("denoise", "noise"):
            D = S[dn]; print(s, dn, {k: v for k, v in D.items() if not k.startswith("mean_")})
    print("untrained", out["untrained"]); print("trained first 30", out["trained_first30"])
    for s, I in out["ig"].items(): print("ig", s, {b: (I[b]["gap_median"], I[b]["name_share_median"], I[b]["top_token_column"][:3]) for b in ("partner", "zero", "zeroname")})
