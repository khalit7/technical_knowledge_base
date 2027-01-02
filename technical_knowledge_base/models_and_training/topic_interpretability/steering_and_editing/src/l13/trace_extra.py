"""trace_extra.py: causal tracing for lesson 13's section 7 (the Hase check), restoring at EVERY piece of the name.

rome_magpie.py's tracing restores one clean state at the name's LAST piece, as Meng et al. do. On magpie that restores
nothing (lesson 5: no single piece of a name is enough), so it cannot pick a layer. This script runs the same tracing
restoring block b's feed-forward output (or attention output, or the stream) at EVERY piece of the name at once, which
is the closest thing magpie has to Meng et al.'s "MLP at the subject tokens", and writes the per-block curve.

Usage: $IT_WORLD/venv/bin/python trace_extra.py <seed> <out.json> [--device cuda]
Same people and new towns as rome_magpie.py main (rungs 300 and 1,000), same noise (3 x the standard deviation of the
name tokens' embedding values, 5 draws, generator 7000 + person id), same measure: P(the person's own town, all pieces,
teacher-forced), share = (P_restored - P_noised) / (P_clean - P_noised)."""
import argparse, json, random, time
import torch
from l13common import model, enc, encp, prefix, PEOPLE, F, dump
ap = argparse.ArgumentParser(); ap.add_argument("seed", type=int); ap.add_argument("out")
ap.add_argument("--device", default="cuda"); ap.add_argument("--limit", type=int, default=0)
A = ap.parse_args(); DEV = A.device; torch.set_grad_enabled(False); torch.set_num_threads(8)
M = model(A.seed, 7539, DEV); NL = M.cfg.n_layers; t0 = time.time()
R = random.Random(13); MAIN = []
for r in F["rungs"]: MAIN += R.sample([p for p in PEOPLE if p["rung"] == r], 50)
SUBJ = [p for p in MAIN if p["rung"] >= 300]
if A.limit: SUBJ = SUBJ[:A.limit]
sd = M.embed.W_E[[t for p in PEOPLE for t in enc(" " + p["name"])]].std().item()
res = dict(seed=A.seed, name_embed_std=sd, people=[])
for p in SUBJ:
    ids = encp(prefix("town", 0, p["name"])); ans = enc(" " + p["town"])
    nh = len(encp(p["name"])); npos = list(range(1, nh))
    x = torch.tensor([ids + ans[:-1]] * 5, device=DEV)
    g = torch.Generator(device=DEV).manual_seed(7000 + p["id"])
    z = torch.randn(5, len(npos), M.cfg.d_model, generator=g, device=DEV) * 3 * sd
    def noise(t, hook): t = t.clone(); t[:, npos] = t[:, npos] + z; return t
    n = len(ids)
    def prob(lg):
        l = lg.float().log_softmax(-1)
        return torch.stack([l[:, n - 1 + j, a] for j, a in enumerate(ans)]).sum(0).exp().mean().item()
    st = {}
    def keepall(t, hook): st[hook.name] = t[0].clone()
    names = [f"blocks.{b}.hook_{k}" for b in range(NL) for k in ("mlp_out", "attn_out", "resid_post")]
    clean = prob(M.run_with_hooks(x[:1], fwd_hooks=[(h, keepall) for h in names]))
    noised = prob(M.run_with_hooks(x, fwd_hooks=[("hook_embed", noise)]))
    def rest(t, hook): t = t.clone(); t[:, npos] = st[hook.name][npos]; return t
    def sh(hs):
        pr = prob(M.run_with_hooks(x, fwd_hooks=[("hook_embed", noise)] + [(h, rest) for h in hs]))
        return (pr - noised) / (clean - noised) if clean - noised > 1e-6 else None
    rec = dict(id=p["id"], name=p["name"], rung=p["rung"], clean=clean, noised=noised)
    for kind in ("mlp_out", "attn_out", "resid_post"):
        rec[kind] = [sh([f"blocks.{b}.hook_{kind}"]) for b in range(NL)]
        rec[kind + "_w3"] = [sh([f"blocks.{c}.hook_{kind}" for c in range(max(0, b - 1), min(NL, b + 2))]) for b in range(NL)]
    res["people"].append(rec)
    if len(res["people"]) % 10 == 0:
        print(len(res["people"]), [None if v is None else round(v, 2) for v in rec["mlp_out"]], f"{time.time() - t0:.0f}s", flush=True)
        dump(res, A.out)
res["seconds"] = time.time() - t0
dump(res, A.out); print("wrote", A.out, f"{res['seconds']:.0f}s")
