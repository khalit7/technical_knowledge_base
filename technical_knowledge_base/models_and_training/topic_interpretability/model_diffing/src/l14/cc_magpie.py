"""cc_magpie.py (lesson 14): train and measure the crosscoders on magpie and its fine-tuned siblings, one seed per GPU hold.

  python cc_magpie.py <k> [--tokens 4e7] [--mus 0.03,0.06,0.12,0.24]

For seed k, on ONE stream of text (common.cc_rows: half magpie's training mix, half chat dialogs), both pairs at once:
  pair "chat"  = (magpie, magpie-chat)        pair "plain" = (magpie, magpie-chat-plain)   (the control)
and for each pair: BatchTopK k = 32 with 3,072 latents ("btk"), BatchTopK k = 32 with 12,288 ("btk4x"), L1 with 3,072 at each mu.
Vectors: the site (after block 3), position 0 left out; each model's vectors divided by its own number c_m (fixed on the first
buffer) so that their mean squared length is 1. Batch 4,096 vectors, Adam lr 4e-4 * sqrt(3072 / n), betas (0.9, 0.999);
L1's mu ramps from 0 over the first 5% of steps. Buffer of 8,192 rows (about 2.1M vectors a model), shuffled.
Measures after training (inference encoding), on HELD-OUT text (cc_rows with another seed: 256 rows) and the diagnostic set:
  fve per model; L0; dead (no firing on the held-out text); D(j) for every latent; the bins chat-only D > 0.9, base-only
  D < 0.1, shared 0.4 to 0.6 (Minder et al.'s bins);
  latent scaling (Minder et al. 2025, eq. 4 and appendix E.2) for every latent with D > 0.9, the 20 with the largest D
  (group "top_D" when D <= 0.9) and 200 random shared ones:
    beta = <Y d, f> / (|f|^2 |d|^2), d = the latent's OTHER-model decoder row, over all held-out and diagnostic tokens;
    targets: error with latent j put back (eps) and reconstruction (r), each for the base and the other model;
    nu_eps = beta_eps_base / beta_eps_other, nu_r = beta_r_base / beta_r_other;
    "specific" (Minder's rule) when nu_eps < 0.2 and nu_r < 0.5 (latents with a negative beta are reported apart);
  labels (diagnostic set): for every latent, the share of its activation (sum of f) on each token label, fit half and test half;
    its label = the fit-half label with the largest share when that share is >= 0.5, else "mixed";
  per planted change (gordon, pellia, signoff) and the frame: the latent with the best F1 on the fit half (fires = f > 0 against
    the label), its D, and its test-half precision and recall.
Outputs: out/cc_s<k>_<pairs>.json; weights ~/kb_data/interp/l14/cc/<pair>_<tag>_s<k>.pt"""
import argparse, json, math, os, sys, time
import numpy as np, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import common as C  # noqa: E402
from crosscoder import Crosscoder  # noqa: E402

BATCH, BUF_ROWS, FWD = 4096, int(os.environ.get("L14_BUF", 8192)), 256


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("seed", type=int); ap.add_argument("--tokens", type=float, default=4e7)
    ap.add_argument("--mus", default="0.03,0.06,0.12,0.24"); ap.add_argument("--pairs", default="chat,plain")
    ap.add_argument("--eval-only", action="store_true")
    a = ap.parse_args(); t0 = time.time(); k = a.seed; dev = "cuda" if torch.cuda.is_available() else "cpu"
    torch.backends.cuda.matmul.allow_tf32 = True
    pairs = a.pairs.split(",")
    M = {w: C.model(w, k, dev) for w in ["base"] + pairs}

    @torch.no_grad()
    def acts(rows):
        out = {w: [] for w in M}
        for i in range(0, len(rows), FWD):
            r = torch.as_tensor(rows[i:i + FWD], device=dev)
            for w, m in M.items():
                got = []
                def fn(t, hook): got.append(t); return t
                with m.hooks(fwd_hooks=[(C.HOOK, fn)]): m(r, fast=True)
                out[w].append(got[0][:, 1:].reshape(-1, 384).half())
        return {w: torch.cat(v) for w, v in out.items()}

    def buffer(j):
        b = acts(C.cc_rows(BUF_ROWS, 1000 * k + j)); p = torch.randperm(len(b["base"]), device=dev)
        return {w: v[p] for w, v in b.items()}

    if a.eval_only:                                           # re-measure saved crosscoders (same code as after training)
        ccs, scale, prev = {}, None, json.load(open(os.path.join(C.OUT, f"cc_s{k}_{a.pairs.replace(',', '_')}.json")))
        for p in pairs:
            for fn in sorted(os.listdir(os.path.join(C.BIG, "cc"))):
                if fn.startswith(p + "_") and fn.endswith(f"_s{k}.pt"):
                    ck = torch.load(os.path.join(C.BIG, "cc", fn), map_location=dev); scale = ck["scale"]
                    cc = Crosscoder(384, ck["n"], kind=ck["kind"], k=ck["k"], mu=ck["mu"]).to(dev); cc.load_state_dict(ck["state"]); ccs[(p, ck["tag"])] = cc
        prev["results"] = evaluate(M, ccs, scale, k, dev); prev["reevaluated"] = True
        C.dump(prev, f"cc_s{k}_{a.pairs.replace(',', '_')}.json"); print("re-evaluated", k, a.pairs); return
    buf = buffer(0)
    scale = {w: float(v.float().pow(2).sum(-1).mean().sqrt()) for w, v in buf.items()}
    specs = [("btk", dict(kind="btk", n=3072, k=32)), ("btk4x", dict(kind="btk", n=12288, k=32))]
    specs += [(f"l1_mu{float(m):g}", dict(kind="l1", n=3072, mu=float(m))) for m in a.mus.split(",")]
    ccs, opts = {}, {}
    for pi, p in enumerate(pairs):
        for si, (tag, sp) in enumerate(specs):
            cc = Crosscoder(384, sp["n"], kind=sp["kind"], k=sp.get("k", 32), mu=sp.get("mu", 0.0), seed=100 * k + 10 * si + pi).to(dev)
            x0 = torch.stack([buf["base"][:65536].float() / scale["base"], buf[p][:65536].float() / scale[p]], 1)
            with torch.no_grad(): cc.b_dec.copy_(x0.mean(0))
            ccs[(p, tag)] = cc; opts[(p, tag)] = torch.optim.Adam(cc.parameters(), lr=4e-4 * math.sqrt(3072 / sp["n"]))
    steps = int(a.tokens // BATCH); pos, j, logs = 0, 0, []
    for step in range(steps):
        if pos + BATCH > len(buf["base"]):
            j += 1; buf = buffer(j); pos = 0
        row = {}
        for (p, tag), cc in ccs.items():
            x = torch.stack([buf["base"][pos:pos + BATCH].float() / scale["base"], buf[p][pos:pos + BATCH].float() / scale[p]], 1)
            if cc.kind == "l1": cc.mu = float(tag.split("mu")[1]) * min(1.0, step / (0.05 * steps))
            tot, mse, f, _ = cc.loss(x)
            opts[(p, tag)].zero_grad(set_to_none=True); tot.backward(); opts[(p, tag)].step()
            if step % 1000 == 0 or step == steps - 1:
                row[f"{p}/{tag}"] = (round(float(mse), 4), round(float((f > 0).float().sum(1).mean()), 1))
        pos += BATCH
        if row:
            logs.append(dict(step=step, r=row)); print(step, round(time.time() - t0), row, flush=True)
    t_train = time.time() - t0
    del buf; torch.cuda.empty_cache()
    res = evaluate(M, ccs, scale, k, dev)
    os.makedirs(os.path.join(C.BIG, "cc"), exist_ok=True)
    for (p, tag), cc in ccs.items():
        torch.save(dict(pair=p, tag=tag, seed=k, scale=scale, n=cc.n, kind=cc.kind, k=cc.k, mu=cc.mu,
                        state={q: v.cpu() for q, v in cc.state_dict().items()}), os.path.join(C.BIG, "cc", f"{p}_{tag}_s{k}.pt"))
    C.dump(dict(script="cc_magpie.py", seed=k, tokens=steps * BATCH, batch=BATCH, scale=scale, specs=specs, log=logs,
                results=res, seconds_train=round(t_train), seconds=round(time.time() - t0)), f"cc_s{k}_{a.pairs.replace(',', '_')}.json")
    print("done", k, round(time.time() - t0))


@torch.no_grad()
def evaluate(M, ccs, scale, k, dev):
    held = C.cc_rows(256, 900 + k)
    hv = {}
    for w, m in M.items():
        got = []
        def fn(t, hook): got.append(t[:, 1:].reshape(-1, 384).float()); return t
        for i in range(0, len(held), 64):
            with m.hooks(fwd_hooks=[(C.HOOK, fn)]): m(torch.as_tensor(held[i:i + 64], device=dev), fast=True)
        hv[w] = torch.cat(got) / scale[w]
    docs = C.diag(); x, msk = C.pad(docs)
    lab = np.full(x.shape, -1); half = np.zeros(x.shape, dtype=bool)
    for i, d in enumerate(docs):
        for t, l in enumerate(d["labels"]):
            if l: lab[i, t] = C.LABELS.index(l)
        half[i, :] = d["half"] == "test"
    dv = {}
    for w, m in M.items():
        got = []
        def fn(t, hook): got.append(t.float()); return t
        for i in range(0, len(x), 256):
            with m.hooks(fwd_hooks=[(C.HOOK, fn)]): m(torch.as_tensor(x[i:i + 256], device=dev), fast=True)
        dv[w] = torch.cat(got)[torch.as_tensor(msk, device=dev)] / scale[w]
    lab_t = torch.as_tensor(lab[msk], device=dev); test_t = torch.as_tensor(half[msk], device=dev)
    # the diagnostic tokens' text around each position, for the examples shown on the page (short, harmless)
    flat_doc = np.repeat(np.arange(len(docs)), msk.sum(1)); flat_pos = np.concatenate([np.nonzero(r)[0] for r in msk])
    out = {}
    nh = len(next(iter(hv.values())))
    lab_all = torch.cat([torch.full((nh,), -1, device=dev), lab_t]); test_all = torch.cat([torch.zeros(nh, dtype=torch.bool, device=dev), test_t])
    L = len(C.LABELS)
    for (p, tag), cc in ccs.items():
        r = {}; n = cc.n
        X = torch.cat([torch.stack([hv["base"], hv[p]], 1), torch.stack([dv["base"], dv[p]], 1)]); N = len(X)
        D = cc.rel_norm()
        top20 = torch.topk(D, 20).indices
        S = torch.unique(torch.cat([torch.nonzero(D > 0.9).flatten(), top20]))
        g = torch.Generator().manual_seed(k); sh = torch.nonzero((D >= 0.4) & (D <= 0.6)).flatten(); sh = sh[torch.randperm(len(sh), generator=g)[:300].to(dev)]
        S = torch.cat([S, sh]); dS = cc.D[S]; dob = (dS[:, 0] * dS[:, 1]).sum(-1); do2 = dS[:, 1].pow(2).sum(-1)
        parts = {"held": slice(0, nh), "diag": slice(nh, N)}
        mu = {nm: X[sl].mean(0) for nm, sl in parts.items()}
        se = {nm: torch.zeros(2, device=dev) for nm in parts}; sv = {nm: torch.zeros(2, device=dev) for nm in parts}; l0 = {nm: 0.0 for nm in parts}
        alive = torch.zeros(n, dtype=torch.bool, device=dev)
        mass = torch.zeros(2, n, L, device=dev); fires = torch.zeros(2, n, L, device=dev); fires_all = torch.zeros(2, n, device=dev)
        fS = torch.zeros(N - nh, len(S), device=dev)
        acc = {q: torch.zeros(len(S), device=dev) for q in ("ff", "eb", "eo", "rb", "ro")}
        for i in range(0, N, 8192):
            x = X[i:i + 8192]; f = cc.encode(x); xh = cc.decode(f); j0 = i
            for nm, sl in parts.items():
                a_, b_ = max(sl.start, j0), min(sl.stop, j0 + len(x))
                if a_ < b_:
                    xs, xhs = x[a_ - j0:b_ - j0], xh[a_ - j0:b_ - j0]
                    se[nm] += (xs - xhs).pow(2).sum(-1).sum(0); sv[nm] += (xs - mu[nm]).pow(2).sum(-1).sum(0); l0[nm] += float((f[a_ - j0:b_ - j0] > 0).float().sum())
            alive |= (f > 0).any(0)
            la = lab_all[i:i + 8192]; ta = test_all[i:i + 8192]
            for hi in (0, 1):
                hm = (ta == bool(hi)) & (la >= 0)
                if hm.any():
                    oh = torch.nn.functional.one_hot(la[hm], L).float()            # [m, L]
                    mass[hi] += f[hm].T @ oh; fires[hi] += (f[hm] > 0).float().T @ oh; fires_all[hi] += (f[hm] > 0).float().sum(0)
            fs = f[:, S]; e = x - xh
            acc["ff"] += fs.pow(2).sum(0)
            acc["eb"] += (fs * (e[:, 0] @ dS[:, 1].T + fs * dob)).sum(0)
            acc["eo"] += (fs * (e[:, 1] @ dS[:, 1].T + fs * do2)).sum(0)
            acc["rb"] += (fs * (xh[:, 0] @ dS[:, 1].T)).sum(0)
            acc["ro"] += (fs * (xh[:, 1] @ dS[:, 1].T)).sum(0)
            if i + len(x) > nh:
                a_ = max(nh, i); fS[a_ - nh:i + len(x) - nh] = fs[a_ - i:]
        for nm, sl in parts.items():
            fve = 1 - se[nm] / sv[nm]
            r[nm] = dict(fve_base=round(float(fve[0]), 4), fve_other=round(float(fve[1]), 4), L0=round(l0[nm] / (sl.stop - sl.start), 2), n_tokens=sl.stop - sl.start)
        r["dead"] = int((~alive).sum())
        Dn = D.cpu().numpy(); al = alive.cpu().numpy()
        r["bins"] = dict(chat_only=int(((Dn > 0.9) & al).sum()), base_only=int(((Dn < 0.1) & al).sum()),
                         shared=int(((Dn >= 0.4) & (Dn <= 0.6) & al).sum()), alive=int(al.sum()))
        r["hist"] = np.histogram(Dn[al], bins=50, range=(0, 1))[0].tolist()
        if n == 3072:
            r["D"] = [round(float(v), 4) for v in Dn]
            r["cos_dec"] = [round(float(v), 3) for v in torch.nn.functional.cosine_similarity(cc.D[:, 0], cc.D[:, 1], dim=-1).cpu()]
        share = mass / mass.sum(-1, keepdim=True).clamp_min(1e-12)
        best = share[0].argmax(-1); bshare = share[0].max(-1).values; msum = mass[0].sum(-1)
        lat = {}; n_sh = 0
        for q, jj in enumerate(S.tolist()):
            grp = "chat_only" if D[jj] > 0.9 else ("top_D" if jj in top20.tolist() else "shared")
            if not alive[jj]: continue
            if grp == "shared":
                n_sh += 1
                if n_sh > 200: continue
            den = float(acc["ff"][q] * do2[q])
            if den == 0: continue
            bb = {nm: float(acc[nm][q]) / den for nm in ("eb", "eo", "rb", "ro")}
            labj = "mixed" if (bshare[jj] < 0.5 or msum[jj] == 0) else C.LABELS[int(best[jj])]
            col = fS[:, q]; ex = []
            if (col > 0).any():
                top = torch.topk(col, min(8, int((col > 0).sum())))
                for v_, qq in zip(top.values.tolist(), top.indices.tolist()):
                    di, pi_ = int(flat_doc[qq]), int(flat_pos[qq]); ids = docs[di]["ids"]
                    ex.append(dict(v=round(v_, 3), pre=C.T.decode(ids[max(1, pi_ - 10):pi_]), tok=C.T.decode([ids[pi_]]),
                                   post=C.T.decode(ids[pi_ + 1:pi_ + 4]), label=docs[di]["labels"][pi_]))
            lat[str(jj)] = dict(group=grp, D=round(float(D[jj]), 4), nb=round(float(cc.D[jj, 0].norm()), 4), no=round(float(cc.D[jj, 1].norm()), 4),
                                beta_eps_base=round(bb["eb"], 4), beta_eps_other=round(bb["eo"], 4), beta_r_base=round(bb["rb"], 4), beta_r_other=round(bb["ro"], 4),
                                nu_eps=round(bb["eb"] / bb["eo"], 4) if bb["eo"] else None, nu_r=round(bb["rb"] / bb["ro"], 4) if bb["ro"] else None,
                                label=labj, share_fit=[round(float(v), 3) for v in share[0, jj]], share_test=[round(float(v), 3) for v in share[1, jj]],
                                test_prec=round(float(share[1, jj, int(best[jj])]), 3), fires_diag=int(fires_all[:, jj].sum()), examples=ex)
        r["latents"] = lat
        bestc = {}
        for c in ("gordon", "pellia", "signoff", "frame"):
            li = C.LABELS.index(c)
            npos = [float(((lab_t == li) & (test_t == bool(hi))).sum()) for hi in (0, 1)]
            tp, fp = fires[0, :, li], fires_all[0] - fires[0, :, li]; fn_ = npos[0] - tp
            f1 = 2 * tp / (2 * tp + fp + fn_).clamp_min(1); jb = int(f1.argmax())
            tp2, fp2 = float(fires[1, jb, li]), float(fires_all[1, jb] - fires[1, jb, li])
            bestc[c] = dict(latent=jb, D=round(float(D[jb]), 4), f1_fit=round(float(f1[jb]), 3), prec_test=round(tp2 / max(1.0, tp2 + fp2), 3),
                            rec_test=round(tp2 / max(1.0, npos[1]), 3), n_test=int(npos[1]))
        r["best_for"] = bestc
        out[f"{p}/{tag}"] = r
        print("eval", p, tag, r["held"], r["bins"], {c: (v["D"], v["f1_fit"], v["prec_test"]) for c, v in bestc.items()}, round(time.time()), flush=True)
        del X, fS; torch.cuda.empty_cache()
    return out


if __name__ == "__main__":
    main()
