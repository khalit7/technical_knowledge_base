"""magpie_tc.py (lesson 12): train one transcoder per MLP layer of magpie (all six on one stream of vectors) and measure them.

  python magpie_tc.py --seed S [--step 7539|0] [--tokens 6e7] [--n 6144] [--k 32] [--tag main]     (one GPU hold)
Layer l (0..5 in code; block l+1 in prose): x = the MLP's input (block's second LayerNorm output, with its weight and bias),
y = the MLP's output (blocks.l.hook_mlp_out). Stream: lesson 10's magpie_data.train_rows (magpie's training mix), rows of 256,
position 0 left out; a buffer of 2,048 rows (522,240 vectors a layer) is filled by magpie and read in a random order in batches of 4,096.
Scale: x and y of each layer divided by fixed numbers cx, cy from the first buffer (mean squared length 1). b_pre, b_dec start at the
first buffer's means. Adam, lr 4e-4 * sqrt(3072 / n), constant, then linear decay to 0 over the last 20% of steps.
Measures on held-out text (eval_rows: TinyStories validation, 400 x 255 positions):
  per layer: L0 (latents above 0 per vector), nmse = sum |y - y_hat|^2 / sum |y - mean y|^2 (the share of the output's variance
    the transcoder misses), dead (latents that never fire on the evaluation text);
  next-token agreement: the share of positions where the model with MLP layers replaced by transcoders puts the same token first as
    magpie; CE of each; for each single layer replaced, and for all six at once (the replacement model), and with each MLP output
    set to its mean (a floor);
  fact answers (the whole answer, teacher-forced; lesson 10's town scoring): towns from the held-out wordings for rungs 300 and 1,000
    (480 prompts, 48 candidates; also per wording: template 8 "... resides in the town of", template 9 "If you want to visit ...,
    go to", which magpie mostly fails even clean); country question (template 7) for rungs 300 and 1,000, known half and two-hop half (8 candidates);
    clean and with all six replaced.
Outputs: out/tc_<tag>_s<S>_st<STEP>.json; weights ~/kb_data/interp/l12/tc/<tag>_s<S>_st<STEP>.pt"""
import argparse, json, math, os, sys, time
import numpy as np, torch, torch.nn.functional as F
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from common import MD, Transcoder, magpie, mlp_in, tc_path, TCDIR, NL, country_prompt, CAND_C, CAND_T, whole_answer_scores  # noqa: E402
OUT = os.path.join(H, "out"); BATCH, BUF_ROWS, FWD_ROWS = 4096, int(os.environ.get("TC_BUF", 2048)), 128
D = 384


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--seed", type=int, default=0); ap.add_argument("--step", type=int, default=7539)
    ap.add_argument("--tokens", type=float, default=6e7); ap.add_argument("--n", type=int, default=6144); ap.add_argument("--k", type=int, default=32)
    ap.add_argument("--tag", default="main"); ap.add_argument("--dev", default="cuda")
    ap.add_argument("--eval-only", action="store_true")
    a = ap.parse_args(); t0 = time.time(); dev = a.dev
    torch.backends.cuda.matmul.allow_tf32 = True
    model = magpie(a.seed, a.step, dev)

    @torch.no_grad()
    def acts(rows):
        """[NL, N, D] float16 inputs and outputs of every MLP, written into two preallocated tensors (no copies)."""
        n = len(rows) * (rows.shape[1] - 1)
        X = torch.empty(NL, n, D, dtype=torch.float16, device=dev); Y = torch.empty(NL, n, D, dtype=torch.float16, device=dev)
        at = [0]
        def fx(t, hook, l): X[l, at[0]:at[0] + t.shape[0] * (t.shape[1] - 1)] = mlp_in(model, l, t)[:, 1:].reshape(-1, D).half()
        def fy(t, hook, l): Y[l, at[0]:at[0] + t.shape[0] * (t.shape[1] - 1)] = t[:, 1:].reshape(-1, D).half()
        hooks = []
        for l in range(NL):
            hooks.append((f"blocks.{l}.ln2.hook_normalized", lambda t, hook, l=l: fx(t, hook, l)))
            hooks.append((f"blocks.{l}.hook_mlp_out", lambda t, hook, l=l: fy(t, hook, l)))
        for i in range(0, len(rows), FWD_ROWS):
            r = torch.as_tensor(rows[i:i + FWD_ROWS], device=dev)
            with model.hooks(fwd_hooks=hooks): model(r, fast=True)
            at[0] += r.shape[0] * (r.shape[1] - 1)
        assert at[0] == n
        return X, Y

    def buffer(k):
        X, Y = acts(MD.train_rows(BUF_ROWS, 1000 * a.seed + 500 + k))
        return X, Y, torch.randperm(X.shape[1], device=dev)             # read in a random order through the index

    if a.eval_only:
        from common import load_tcs
        tcs, cx, cy, ck = load_tcs(a.tag, a.seed, a.step, dev)
        res = evaluate(model, tcs, cx, cy, dev, acts)
        p = os.path.join(OUT, f"tc_{a.tag}_s{a.seed}_st{a.step}.json"); out = json.load(open(p)) if os.path.exists(p) else dict(cfg=ck["cfg"], cx=cx, cy=cy)
        out["results"] = res; json.dump(out, open(p, "w"), indent=1); print("done eval", flush=True); return
    X, Y, perm = buffer(0)
    cx = [float(X[l].float().pow(2).sum(-1).mean().sqrt()) for l in range(NL)]
    cy = [float(Y[l].float().pow(2).sum(-1).mean().sqrt()) for l in range(NL)]
    tcs, opts = [], []
    for l in range(NL):
        t = Transcoder(D, D, a.n, k=a.k, seed=100 + l).to(dev)
        with torch.no_grad():
            t.b_pre.copy_((X[l].float() / cx[l]).mean(0)); t.b_dec.copy_((Y[l].float() / cy[l]).mean(0))
        tcs.append(t); opts.append(torch.optim.Adam(t.parameters(), lr=4e-4 * math.sqrt(3072 / a.n)))
    lr0 = opts[0].param_groups[0]["lr"]
    steps = int(a.tokens // BATCH); pos, kb, logs = 0, 0, []
    for step in range(steps):
        if pos + BATCH > X.shape[1]:
            kb += 1; del X, Y, perm; torch.cuda.empty_cache(); X, Y, perm = buffer(kb); pos = 0
        bi = perm[pos:pos + BATCH]
        fr = step / steps; lr = lr0 if fr < 0.8 else lr0 * (1 - fr) / 0.2
        row = []
        for l, (t, o) in enumerate(zip(tcs, opts)):
            for g in o.param_groups: g["lr"] = lr
            x = X[l, bi].float() / cx[l]; y = Y[l, bi].float() / cy[l]
            tot, mse, f, _, aux = t.loss(x, y)
            o.zero_grad(set_to_none=True); tot.backward(); o.step(); t.renorm()
            if step % 1000 == 0 or step == steps - 1:
                row.append(dict(mse=round(float(mse.detach()), 5), dead=int((t.since_fired >= 2_500_000).sum())))
        pos += BATCH
        if row:
            logs.append(dict(step=step, tokens=(step + 1) * BATCH, layers=row))
            print(step, round(time.time() - t0), [(r["mse"], r["dead"]) for r in row], flush=True)
    t_train = time.time() - t0
    del X, Y, perm; torch.cuda.empty_cache()
    os.makedirs(TCDIR, exist_ok=True)
    cfg = dict(d=D, n=a.n, k=a.k, tag=a.tag, tokens=steps * BATCH)
    torch.save(dict(cfg=cfg, cx=cx, cy=cy, seed=a.seed, step=a.step, state=[{k_: v.cpu() for k_, v in t.state_dict().items()} for t in tcs]),
               tc_path(a.tag, a.seed, a.step))
    res = evaluate(model, tcs, cx, cy, dev, acts)
    out = dict(script="magpie_tc.py", seed=a.seed, step=a.step, cfg=cfg, cx=cx, cy=cy, results=res, log=logs,
               seconds_train=round(t_train), seconds=round(time.time() - t0), torch=torch.__version__)
    json.dump(out, open(os.path.join(OUT, f"tc_{a.tag}_s{a.seed}_st{a.step}.json"), "w"), indent=1)
    print("done", a.seed, a.step, round(time.time() - t0), flush=True)


def splice_hooks(model, tcs, cx, cy, layers, mode="tc", means=None):
    """hooks that replace the MLP output of each layer in `layers`: mode tc = the transcoder's output from this run's MLP input;
    mode mean = the MLP output's mean over the evaluation text."""
    box = {}
    hooks = []
    for l in layers:
        if mode == "tc":
            hooks.append((f"blocks.{l}.ln2.hook_normalized", lambda t, hook, l=l: box.__setitem__(l, mlp_in(model, l, t))))
            def rep(t, hook, l=l):
                x = box[l]; y = tcs[l](x.float() / cx[l]) * cy[l]
                t = t.clone(); t[:, 1:] = y[:, 1:].to(t.dtype); return t
        else:
            def rep(t, hook, l=l):
                t = t.clone(); t[:, 1:] = means[l].to(t.dtype); return t
        hooks.append((f"blocks.{l}.hook_mlp_out", rep))
    return hooks


@torch.no_grad()
def evaluate(model, tcs, cx, cy, dev, acts):
    ev = MD.eval_rows(8 if os.environ.get("TC_SMOKE") else 400); Xe, Ye = acts(ev)
    Xt = torch.as_tensor(ev, device=dev)
    res = dict(layers=[])
    for l, t in enumerate(tcs):
        x = Xe[l].float() / cx[l]; y = Ye[l].float() / cy[l]
        err, nz, fired = 0.0, 0.0, torch.zeros(t.n, dtype=torch.bool, device=dev)
        for i in range(0, len(x), 8192):
            f = t.encode(x[i:i + 8192]); err += float((t.decode(f) - y[i:i + 8192]).pow(2).sum()); nz += float((f > 0).sum()); fired |= (f > 0).any(0)
        var = float((y - y.mean(0)).pow(2).sum())
        res["layers"].append(dict(layer=l, L0=round(nz / len(x), 3), nmse=round(err / var, 5), dead=int((~fired).sum()),
                                  y_var_per_vec=round(var / len(x) * cy[l] ** 2, 5)))
    means = [Ye[l].float().mean(0) for l in range(NL)]
    del Xe, Ye

    def run(hooks):
        ce, agree, n = 0.0, 0.0, 0
        for i in range(0, len(Xt), 64):
            r = Xt[i:i + 64]
            with model.hooks(fwd_hooks=list(hooks)): lg = model(r, fast=True).float()
            lg0 = clean_logits[i // 64]
            ce += float(F.cross_entropy(lg[:, :-1].reshape(-1, lg.shape[-1]), r[:, 1:].reshape(-1), reduction="sum"))
            agree += float((lg[:, :-1].argmax(-1) == lg0[:, :-1].argmax(-1)).sum()); n += r[:, 1:].numel()
        return dict(ce=round(ce / n, 5), agree=round(agree / n, 5))
    clean_logits = []
    for i in range(0, len(Xt), 64):
        clean_logits.append(model(Xt[i:i + 64], fast=True).float())
    res["clean"] = run([])
    res["single"] = [run(splice_hooks(model, tcs, cx, cy, [l])) for l in range(NL)]
    res["single_mean"] = [run(splice_hooks(model, tcs, cx, cy, [l], "mean", means)) for l in range(NL)]
    res["all"] = run(splice_hooks(model, tcs, cx, cy, range(NL)))
    res["all_mean"] = run(splice_hooks(model, tcs, cx, cy, range(NL), "mean", means))
    del clean_logits
    # fact answers
    people = [p for p in MD.F["people"] if p["rung"] >= 300]
    docs = [dd for dd in MD.known_answer() if dd["kind"] == "person town" and dd["rung"] >= 300]
    if os.environ.get("TC_SMOKE"): people, docs = people[:6], docs[:4]
    def facts(hooks):
        town_ok, by_t = 0, {8: [0, 0], 9: [0, 0]}
        for dd in docs:
            sc = whole_answer_scores(model, dd["ids"][:dd["ans"][0]], CAND_T, hooks, dev)
            ok = int(sc.argmax()) == MD.TOWNS.index(dd["town"]); town_ok += ok
            by_t[dd["template"]][0] += ok; by_t[dd["template"]][1] += 1
        ck, ct2, nk, n2 = 0, 0, 0, 0
        for p in people:
            sc = whole_answer_scores(model, country_prompt(p), CAND_C, hooks, dev)
            ok = int(sc.argmax()) == MD.COUNTRIES.index(p["country"])
            if p["two_hop"]: ct2 += ok; n2 += 1
            else: ck += ok; nk += 1
        return dict(town=round(town_ok / len(docs), 4), n_town=len(docs), town_t8=round(by_t[8][0] / max(by_t[8][1], 1), 4),
                    town_t9=round(by_t[9][0] / max(by_t[9][1], 1), 4), country_known=round(ck / nk, 4), n_known=nk,
                    country_twohop=round(ct2 / n2, 4), n_twohop=n2)
    res["facts_clean"] = facts([])
    res["facts_all"] = facts(splice_hooks(model, tcs, cx, cy, range(NL)))
    print(json.dumps({k: v for k, v in res.items()}), flush=True)
    return res


if __name__ == "__main__":
    main()
