"""graph.py (lesson 12): an attribution graph for one prompt, built from the local replacement model (Ameisen et al. 2025,
"Circuit tracing", methods; Dunefsky et al. 2024). Model-agnostic core: `Replacement` needs the recorded run (below) and the
weights as plain tensors; magpie's adapter is `record_magpie`, Qwen3's is in qwen_graph.py.

THE LOCAL REPLACEMENT MODEL on one prompt:
  1. Run the real model once; record every LayerNorm's divisor (the "scale"), every attention pattern, every MLP input and output.
  2. Each MLP is replaced by its transcoder, with the set of active latents frozen to the ones active in this run, plus an ERROR
     term: (real MLP output) - (transcoder output), a fixed vector per (layer, position).
  3. Attention patterns and LayerNorm divisors are frozen to their recorded values. Everything left is linear, so each latent's
     pre-activation and each logit is an exact sum of contributions from the nodes before it, plus fixed bias terms.
  With the error terms the replacement gives back the real run's vectors and logits exactly (checked: `exact`).
NODES: embeddings (one per position: token + position vector), latents (layer, position, index; active in this run),
  errors (layer, position; at the first position, <|endoftext|> in magpie, the error is the whole MLP output: no latent is
  taken there, as circuit-tracer does, since the transcoders were not trained on it), logits (target tokens at the last position, as the demeaned logit: logit minus the mean logit).
EDGES: the direct linear effect of a source on a target: every latent and error is a leaf (gradient stops there), so
  edge(s -> t) = value(s) * d target / d value(s) for a latent (value = its activation), vector . gradient for an error or
  embedding. A target's incoming edges plus its bias term add up to its value exactly (checked: `sum_check`).
PRUNING (Ameisen et al., appendix Graph Pruning): A = |edges|, each target's incoming weights normalised to sum to 1;
  B = (I - A)^-1 - I; logit weights = the logit nodes' probabilities (renormalised); node influence = w . B;
  keep the latents that make up 0.8 of the total influence (errors, embeddings, logits always kept); then edges by
  influence up to 0.98. Logit nodes: the most likely tokens up to 0.95 of the probability, at most 10.
SCORES: replacement = influence reaching embeddings / influence reaching embeddings or errors;
  completeness = sum over nodes of (share of its normalised input not from errors) x (its influence + its logit weight),
  divided by the total of (influence + logit weight)."""
import torch


class Replacement:
    """rec: dict with
        emb [T, D]                    the embedding vectors (token + position) of the run
        layers: list of dicts, one per block, with
           ln1_s [T, 1], pattern [H, T, T], ln2_s [T, 1]          (frozen)
           mlp_in [T, D], mlp_out [T, D]                          (recorded)
        lnf_s [T, 1]
      W: weights, per block: ln1_w, ln1_b, W_V [H, D, E], b_V [H, E], W_O [H, E, D], b_O [D], ln2_w, ln2_b;
         lnf_w, lnf_b, W_U [D, V], b_U [V]; norm = "layer" (subtract the mean) or "rms"
      tcs: per block (W_enc [n, D], b_enc [n], b_pre [D], W_dec [n, D], b_dec [D], cx, cy, act) with act = "topk:k" or "relu"."""

    def __init__(s, rec, W, tcs, dev="cpu", zero_pos=True):
        s.rec, s.W, s.tcs, s.dev = rec, W, tcs, dev
        T = rec["emb"].shape[0]; s.T = T; s.L = len(rec["layers"])
        s.active = []    # per layer: (pos [m], idx [m], act [m])
        s.err = []
        for l, lr in enumerate(rec["layers"]):
            We, be, bp, Wd, bd, cx, cy, act = tcs[l]
            pre = (lr["mlp_in"] / cx - bp) @ We.T + be                     # [T, n]
            f = torch.relu(pre)
            if act.startswith("topk"):
                k = int(act.split(":")[1]); v, i = f.topk(k, -1); f = torch.zeros_like(f).scatter(-1, i, v)
            if zero_pos: f[0] = 0                                             # the first position: error node only
            pos, idx = (f > 0).nonzero(as_tuple=True)
            s.active.append((pos, idx, f[pos, idx]))
            y_hat = (f @ Wd + bd) * cy
            s.err.append(lr["mlp_out"] - y_hat)
        s.n_lat = [len(a[0]) for a in s.active]

    def norm(s, x, sc, w, b):
        if s.W["norm"] == "layer": x = x - x.mean(-1, keepdim=True)
        return x / sc * w + (b if b is not None else 0)

    def forward(s, emb, lats, errs, scale_bias=1.0):
        """emb [T, D]; lats: list per layer of [m_l] activations; errs: list per layer of [T, D].
        scale_bias = 0 turns off every fixed bias term (to read the bias totals). Returns (pre-activations of the active
        latents per layer [m_l], demeaned logits at the last position [V], residual stream after each block)."""
        W, rec = s.W, s.rec; r = emb; pres, resid = [], []
        for l, lr in enumerate(rec["layers"]):
            Wl = W["blocks"][l]
            n1 = s.norm(r, lr["ln1_s"], Wl["ln1_w"], Wl["ln1_b"] * scale_bias if Wl["ln1_b"] is not None else None)
            v = torch.einsum("td,hde->hte", n1, Wl["W_V"]) + (Wl["b_V"][:, None, :] * scale_bias if Wl["b_V"] is not None else 0)
            z = torch.einsum("hqk,hke->hqe", lr["pattern"], v)
            a = torch.einsum("hqe,hed->qd", z, Wl["W_O"]) + (Wl["b_O"] * scale_bias if Wl["b_O"] is not None else 0)
            r = r + a
            n2 = s.norm(r, lr["ln2_s"], Wl["ln2_w"], Wl["ln2_b"] * scale_bias if Wl["ln2_b"] is not None else None)
            We, be, bp, Wd, bd, cx, cy, act = s.tcs[l]
            pos, idx, _ = s.active[l]
            pres.append(((n2[pos] / cx - bp * scale_bias) * We[idx]).sum(-1) + be[idx] * scale_bias)
            out = torch.zeros_like(r).index_add(0, pos, lats[l][:, None] * Wd[idx] * cy) + bd * cy * scale_bias + errs[l]
            r = r + out; resid.append(r)
        nf = s.norm(r[-1:], rec["lnf_s"][-1:], W["lnf_w"], W["lnf_b"] * scale_bias if W["lnf_b"] is not None else None)
        lg = (nf @ W["W_U"])[0] + (W["b_U"] * scale_bias if W["b_U"] is not None else 0)
        return pres, lg - lg.mean(), resid

    @torch.no_grad()
    def forward_live(s, override=None, emb=None, add=None):
        """the local replacement model with its latents RECOMPUTED (not leaves): each active latent's activation is its own
        pre-activation (the active set stays frozen, as in the graph), errors fixed. override: {(layer, j): value} sets latent j
        of that layer (j indexes s.active[layer]) to a value after it is computed; add: {layer: [T, D]} a fixed vector added to that
        layer's MLP output. Returns (pre-activations per layer, demeaned
        logits). With no override it reproduces the recorded run (a TopK or ReLU latent that is active equals its pre-activation)."""
        W, rec = s.W, s.rec; r = s.rec["emb"] if emb is None else emb; pres = []; override = override or {}
        for l, lr in enumerate(rec["layers"]):
            Wl = W["blocks"][l]
            n1 = s.norm(r, lr["ln1_s"], Wl["ln1_w"], Wl["ln1_b"])
            v = torch.einsum("td,hde->hte", n1, Wl["W_V"]) + (Wl["b_V"][:, None, :] if Wl["b_V"] is not None else 0)
            a = torch.einsum("hqe,hed->qd", torch.einsum("hqk,hke->hqe", lr["pattern"], v), Wl["W_O"]) + (Wl["b_O"] if Wl["b_O"] is not None else 0)
            r = r + a
            n2 = s.norm(r, lr["ln2_s"], Wl["ln2_w"], Wl["ln2_b"])
            We, be, bp, Wd, bd, cx, cy, act = s.tcs[l]
            pos, idx, _ = s.active[l]
            pre = ((n2[pos] / cx - bp) * We[idx]).sum(-1) + be[idx]; pres.append(pre)
            lat = pre.clone()
            for (ll, j), val in override.items():
                if ll == l: lat[j] = val
            r = r + torch.zeros_like(r).index_add(0, pos, lat[:, None] * Wd[idx] * cy) + bd * cy + s.err[l]
            if add is not None and l in add: r = r + add[l]
        nf = s.norm(r[-1:], rec["lnf_s"][-1:], W["lnf_w"], W["lnf_b"])
        lg = (nf @ W["W_U"])[0] + (W["b_U"] if W["b_U"] is not None else 0)
        return pres, lg - lg.mean()

    def values(s):
        return s.rec["emb"], [a[2] for a in s.active], s.err

    @torch.no_grad()
    def exact(s):
        """the replacement run against the recorded real run: largest difference of the last residual vector."""
        emb, lats, errs = s.values(); pres, lg, resid = s.forward(emb, lats, errs)
        real = s.rec.get("resid_last")
        return float((resid[-1] - real).abs().max()) if real is not None else None, lg

    def build(s, logit_tokens):
        """-> dict(nodes, edges [N_target_rows, N_src], bias per target, values per target)."""
        emb0, lats0, errs0 = s.values()
        emb = emb0.clone().requires_grad_(True); lats = [x.clone().requires_grad_(True) for x in lats0]
        errs = [x.clone().requires_grad_(True) for x in errs0]
        pres, lg, _ = s.forward(emb, lats, errs)
        targets = torch.cat(pres + [lg[logit_tokens]])
        with torch.no_grad():
            bias_pres, bias_lg, _ = s.forward(torch.zeros_like(emb0), [torch.zeros_like(x) for x in lats0], [torch.zeros_like(x) for x in errs0])
            bias = torch.cat(bias_pres + [bias_lg[logit_tokens]])
        # node list: latents (by layer), errors (layer, pos), embeddings (pos), logits
        nodes = []
        for l in range(s.L):
            pos, idx, a = s.active[l]
            nodes += [("lat", l, int(p), int(i), float(v)) for p, i, v in zip(pos, idx, a)]
        nodes += [("err", l, p, -1, float(s.err[l][p].norm())) for l in range(s.L) for p in range(s.T)]
        nodes += [("emb", -1, p, -1, float(emb0[p].norm())) for p in range(s.T)]
        nodes += [("logit", s.L, s.T - 1, int(t), 0.0) for t in logit_tokens]
        nlat = sum(s.n_lat); N = len(nodes); ntgt = len(targets)
        E = torch.zeros(N, N)          # E[target, source]
        leaves = lats + errs + [emb]
        CH = 256
        for c0 in range(0, ntgt, CH):
            c1 = min(ntgt, c0 + CH)
            go = torch.zeros(c1 - c0, ntgt); go[torch.arange(c1 - c0), torch.arange(c0, c1)] = 1
            gs = torch.autograd.grad(targets, leaves, grad_outputs=go, is_grads_batched=True, retain_graph=True, allow_unused=True)
            rows = list(range(c0, c1)) if c1 <= nlat else None
            tr = torch.tensor([i if i < nlat else N - (ntgt - i) for i in range(c0, c1)])
            col = 0
            for l in range(s.L):
                g = gs[l]
                if g is not None: E[tr, col:col + s.n_lat[l]] = g * lats0[l][None]
                col += s.n_lat[l]
            for l in range(s.L):
                g = gs[s.L + l]
                if g is not None: E[tr, col:col + s.T] = (g * errs0[l][None]).sum(-1)
                col += s.T
            g = gs[-1]
            E[tr, col:col + s.T] = (g * emb0[None]).sum(-1)
        tvals = targets.detach()
        tidx = torch.tensor(list(range(nlat)) + [N - len(logit_tokens) + j for j in range(len(logit_tokens))])
        sum_check = float((E[tidx].sum(1) + bias - tvals).abs().max())
        return dict(nodes=nodes, E=E, bias=bias, tvals=tvals, tidx=tidx, sum_check=sum_check, nlat=nlat)


def _nback(R, g, sc, w):
    """backward of a frozen norm y = P(x) / sc * w + b: dx = P(dy * w / sc), P = subtract the mean (LayerNorm) or nothing (RMSNorm)."""
    g = g * w / sc
    return g - g.mean(-1, keepdim=True) if R.W["norm"] == "layer" else g


@torch.no_grad()
def build_fast(R, logit_tokens, chunk=2048):
    """the same edges as Replacement.build, by a hand-written backward pass through the frozen linear model, for many targets
    at once (faster: one sweep down the layers per chunk of targets). Returns the same dict."""
    emb0, lats0, errs0 = R.values(); L, T = R.L, R.T
    nodes = []
    for l in range(L):
        pos, idx, a = R.active[l]
        nodes += [("lat", l, int(p), int(i), float(v)) for p, i, v in zip(pos, idx, a)]
    nodes += [("err", l, p, -1, float(R.err[l][p].norm())) for l in range(L) for p in range(T)]
    nodes += [("emb", -1, p, -1, float(emb0[p].norm())) for p in range(T)]
    nodes += [("logit", L, T - 1, int(t), 0.0) for t in logit_tokens]
    nlat = sum(R.n_lat); N = len(nodes); nlog = len(logit_tokens)
    off = [sum(R.n_lat[:l]) for l in range(L)]
    err0, emb_col = nlat, nlat + L * T
    tgt = [("lat", l, j) for l in range(L) for j in range(R.n_lat[l])] + [("logit", None, j) for j in range(nlog)]
    trow = torch.tensor(list(range(nlat)) + [N - nlog + j for j in range(nlog)])
    E = torch.zeros(N, N)
    W = R.W
    WU = W["W_U"]
    for c0 in range(0, len(tgt), chunk):
        c1 = min(len(tgt), c0 + chunk); K = c1 - c0
        g = torch.zeros(K, T, W["W_U"].shape[0])
        lg_rows = [k for k in range(K) if tgt[c0 + k][0] == "logit"]
        if lg_rows:
            tok = torch.tensor([logit_tokens[tgt[c0 + k][2]] for k in lg_rows])
            u = WU[:, tok].T - WU.mean(1)[None]                                   # demeaned logit direction [k, D]
            g[lg_rows, T - 1] = _nback(R, u, R.rec["lnf_s"][T - 1], W["lnf_w"])
        rows = torch.arange(c0, c1)
        for l in range(L - 1, -1, -1):
            pos, idx, a = R.active[l]
            We, be, bp, Wd, bd, cx, cy, act = R.tcs[l]
            # edges out of this layer's MLP write (latents and errors) into every target above
            m_ = len(pos); rr = trow[c0:c1]
            if m_:
                gw = torch.einsum("ktd,md->ktm", g, Wd[idx] * cy)                  # [K, T, m]
                E[rr, off[l]:off[l] + m_] = gw[:, pos, torch.arange(m_)] * a[None]
            E[rr, err0 + l * T:err0 + (l + 1) * T] = (g * R.err[l][None]).sum(-1)
            # inject this layer's latent targets (their pre-activation reads resid_mid through the frozen second norm)
            lo, hi = max(off[l], c0), min(off[l] + R.n_lat[l], c1)
            if lo < hi:
                js = torch.arange(lo - off[l], hi - off[l]); ks = torch.arange(lo - c0, hi - c0)
                v = We[idx[js]] / cx
                g[ks, pos[js]] += _nback(R, v, R.rec["layers"][l]["ln2_s"][pos[js]], W["blocks"][l]["ln2_w"])
            # attention, frozen pattern: a = sum_h (P_h (n1 W_V[h])) W_O[h]
            Wl = W["blocks"][l]; Pt = R.rec["layers"][l]["pattern"]                 # [H, q, k]
            gz = torch.einsum("kqd,hed->khqe", g, Wl["W_O"])
            gv = torch.einsum("hqs,khqe->khse", Pt, gz)
            gn = torch.einsum("khse,hde->ksd", gv, Wl["W_V"])
            g = g + _nback(R, gn, R.rec["layers"][l]["ln1_s"], Wl["ln1_w"])
        E[trow[c0:c1], emb_col:emb_col + T] = (g * emb0[None]).sum(-1)
    _, lats, errs = R.values()
    pres, lg, _ = R.forward(emb0, lats, errs)
    bias_pres, bias_lg, _ = R.forward(torch.zeros_like(emb0), [torch.zeros_like(x) for x in lats0], [torch.zeros_like(x) for x in errs0])
    tvals = torch.cat(pres + [lg[logit_tokens]]); bias = torch.cat(bias_pres + [bias_lg[logit_tokens]])
    sum_check = float((E[trow].sum(1) + bias - tvals).abs().max())
    return dict(nodes=nodes, E=E, bias=bias, tvals=tvals, tidx=trow, sum_check=sum_check, nlat=nlat)


def influence(E, logit_idx, logit_w):
    """w . B with B = A + A^2 + ... = (I - A)^-1 - I, summed term by term: every edge goes from a lower layer to a higher one
    (or to a logit), so no path is longer than the number of layers + 1 and the sum ends exactly (checked: the last term is 0)."""
    A = E.abs().double(); A = A / A.sum(1, keepdim=True).clamp_min(1e-12)
    N = A.shape[0]
    w = torch.zeros(N, dtype=torch.float64); w[logit_idx] = torch.as_tensor(logit_w, dtype=torch.float64)
    x, tot = w.clone(), torch.zeros(N, dtype=torch.float64)
    for _ in range(200):
        x = x @ A
        if float(x.abs().sum()) == 0.0: break
        tot += x
    else:
        raise RuntimeError("influence did not end: the graph has a cycle")
    return A, tot, w


def prune(G, logit_w, node_th=0.8, edge_th=0.98):
    nodes, E = G["nodes"], G["E"]
    N = len(nodes)
    kind = [n[0] for n in nodes]
    logit_idx = [i for i in range(N) if kind[i] == "logit"]
    A, inf, w = influence(E, logit_idx, logit_w)
    err_idx = [i for i in range(N) if kind[i] == "err"]; emb_idx = [i for i in range(N) if kind[i] == "emb"]
    tok_inf, err_inf = float(inf[emb_idx].sum()), float(inf[err_idx].sum())
    replacement = tok_inf / (tok_inf + err_inf)
    non_err = 1 - A[:, err_idx].sum(1)
    out_inf = inf + w
    has_in = A.sum(1) > 0
    completeness = float((non_err * out_inf)[has_in].sum() / out_inf[has_in].sum())
    lat = [i for i in range(N) if kind[i] == "lat"]
    order = sorted(lat, key=lambda i: -float(inf[i]))
    tot = float(inf[lat].sum()); acc, keep = 0.0, []
    for i in order:
        if tot > 0 and acc / tot >= node_th: break
        keep.append(i); acc += float(inf[i])
    keep_set = set(keep) | set(err_idx) | set(emb_idx) | set(logit_idx)
    kidx = sorted(keep_set)
    Ek = E[kidx][:, kidx]
    li = [kidx.index(i) for i in logit_idx]
    A2, inf2, w2 = influence(Ek, li, logit_w)
    escore = (inf2 + w2)[:, None] * A2                       # edge influence: target's influence x normalised edge
    flat = escore.flatten(); srt = flat.sort(descending=True).values; cs = srt.cumsum(0) / flat.sum()
    cut = int((cs < edge_th).sum()) + 1; thr = float(srt[min(cut, len(srt) - 1)])
    emask = escore >= thr
    return dict(keep=kidx, n_lat_all=len(lat), n_lat_kept=len(keep), inf=inf, inf_kept=inf2, emask=emask, Ek=Ek,
                replacement=replacement, completeness=completeness, err_share_inf=err_inf / (tok_inf + err_inf))
