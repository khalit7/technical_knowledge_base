"""l7_final.py: the finished models (last checkpoint, step 7,539) and their untrained start (step 0): which heads do the
copying, what removing them does, and which input path of the induction head needs the previous-token head.
Usage: python l7_final.py <device> <run> ...  -> ~/kb_data/interp/l7/final/<run>.json
Reads the head scores at the last checkpoint from ckpts/<run>.json (l7_ckpts.py). On framed(100, 30):
  heads      the induction head I = the highest prefix-matching score (framed) outside block 1; the previous-token head P =
             the highest previous-token score in the blocks before I's.
  ablate     mean-ablation (lesson 1) of every head alone; of P and I together; of 20 random pairs of other heads
             (random.Random(700 + seed)); of every head with prefix score over 0.3 (magpie can have several).
  paths      P's output replaced by its mean only in I's query, key or value input (the other two inputs see the real
             vectors); the same for all heads of the blocks before I's. Measured: I's prefix score, second-copy loss.
  icl        the in-context learning score (ts_rows, 3,000 rows) with nothing removed, with I, with P and I, with random
             pairs (5 of the 20).
  untrained  the same loss and scores at step 0 with the same P and I (the control: no training, no copying)."""
import random, sys
from l7lib import *

dev = sys.argv[1]; runs = sys.argv[2:]
FR = framed(); FR["x"] = FR["x"].to(dev); IC = ts_rows().to(dev)

@torch.no_grad()
def icl_ablated(m, heads):
    hooks_all = []
    if heads:
        # mean over the rows at each position, computed on the same rows in batches
        sums = {}; n = 0
        for i in range(0, IC.shape[0], 250):
            _, c = m.run_with_cache(IC[i:i + 250], names_filter=lambda k: k.endswith("hook_z"))
            for l, h in heads:
                s = c[f"blocks.{l}.attn.hook_z"][:, :, h].sum(0); sums[(l, h)] = sums.get((l, h), 0) + s
            n += min(250, IC.shape[0] - i); del c
        for l, h in heads:
            mu = sums[(l, h)] / n
            def f(z, hook, h=h, mu=mu): z = z.clone(); z[:, :, h] = mu; return z
            hooks_all.append((f"blocks.{l}.attn.hook_z", f))
    tot = torch.zeros(IC.shape[1] - 1)
    for i in range(0, IC.shape[0], 250):
        x = IC[i:i + 250]; lg = m.run_with_hooks(x, fwd_hooks=hooks_all)
        tot += F.cross_entropy(lg[:, :-1].float().transpose(1, 2), x[:, 1:], reduction="none").sum(0).cpu()
    per = tot / IC.shape[0]; return (per[199] - per[19]).item()

for run in runs:
    seed = int(run[-1]); ck = json.load(open(os.path.join(BIG, "ckpts", f"{run}.json")))
    last = str(steps_of(run)[-1]); e = ck[last]
    pre, prv = torch.tensor(e["prefix_framed"]), torch.tensor(e["prev"])
    nl, nh = pre.shape; pre_up = pre.clone(); pre_up[0] = -1
    I = divmod(pre_up.argmax().item(), nh); pv = prv[:I[0]]; P = divmod(pv.argmax().item(), nh)
    allh = [(l, h) for l in range(nl) for h in range(nh)]
    res = dict(run=run, I=I, P=P, I_name=hname(*I), P_name=hname(*P), heads_over_0_3=[hname(l, h) for l, h in allh if pre[l, h] > 0.3])
    for st in (int(last), 0):
        m = load(run, st, dev); r = {}
        base = run_ablated(m, FR, []); r["none"] = dict(first=base["first"], second=base["second"], prefix_I=base["prefix"][I].item())
        r["single"] = {hname(l, h): run_ablated(m, FR, [(l, h)])["second"] for l, h in allh}
        pi = run_ablated(m, FR, [P, I]); r["P_and_I"] = dict(second=pi["second"], first=pi["first"])
        R = random.Random(700 + seed); others = [x for x in allh if x not in (P, I)]
        pairs = [R.sample(others, 2) for _ in range(20)]
        r["random_pairs"] = [dict(heads=[hname(*a), hname(*b)], second=run_ablated(m, FR, [a, b])["second"]) for a, b in pairs]
        big = [x for x in allh if pre[x] > 0.3]
        if len(big) > 1:
            r["all_over_0_3"] = run_ablated(m, FR, big)["second"]
            r["random_sets_same_size"] = [run_ablated(m, FR, R.sample([x for x in allh if x not in big], len(big)))["second"] for _ in range(20)]
        paths = {}
        for p in "qkv":
            a = run_path(m, FR, [P], I[0], p, [I]); b = run_path(m, FR, [x for x in allh if x[0] < I[0]], I[0], p, [I])
            paths[p] = dict(P_prefix_I=a["prefix"][I].item(), P_second=a["second"], before_prefix_I=b["prefix"][I].item(), before_second=b["second"])
        r["paths"] = paths
        if st != 0:
            r["icl"] = dict(none=icl_ablated(m, []), I=icl_ablated(m, [I]), P_and_I=icl_ablated(m, [P, I]),
                            random_pairs=[icl_ablated(m, [a, b]) for a, b in pairs[:5]])
        res["final" if st else "untrained"] = r
        print(run, st, "I", hname(*I), "P", hname(*P), "second %.2f first %.2f | P+I %.2f | rand med %.2f | k-path %.2f q %.2f v %.2f" % (
            r["none"]["second"], r["none"]["first"], pi["second"], float(np.median([x["second"] for x in r["random_pairs"]])),
            paths["k"]["P_second"], paths["q"]["P_second"], paths["v"]["P_second"]), flush=True)
        del m
    dump(res, os.path.join(BIG, "final", f"{run}.json"))
print("done")
