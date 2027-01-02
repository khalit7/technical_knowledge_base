"""l7_time.py: through training, how much of the in-context learning score the induction head carries, and what the
previous-token and induction heads attend to on one short example (for the figures).
Usage: python l7_time.py <device> <run> ...  -> ~/kb_data/interp/l7/time/<run>.json. Needs final/<run>.json (l7_final.py)
for the heads I and P (named at the last checkpoint and followed back through training). At every kept checkpoint:
  icl, icl_I, icl_PI   the in-context learning score (ts_rows, 3,000 rows) as is, with I mean-ablated, with P and I;
                       for magpie also icl_big: every head over 0.3 at the end mean-ablated.
  pat_I, pat_P         attention of I and P on the display example: framed(1, 10, seed 21)."""
import sys
from l7lib import *

dev = sys.argv[1]; runs = sys.argv[2:]
IC = ts_rows().to(dev); EX = framed(1, 10, 21); EX["x"] = EX["x"].to(dev)

@torch.no_grad()
def icl_abl(m, heads):
    hooks = []
    if heads:
        sums = {}
        for i in range(0, IC.shape[0], 500):
            _, c = m.run_with_cache(IC[i:i + 500], names_filter=lambda k: k.endswith("hook_z"))
            for l, h in heads: sums[(l, h)] = sums.get((l, h), 0) + c[f"blocks.{l}.attn.hook_z"][:, :, h].sum(0)
            del c
        for l, h in heads:
            mu = sums[(l, h)] / IC.shape[0]
            def f(z, hook, h=h, mu=mu): z = z.clone(); z[:, :, h] = mu; return z
            hooks.append((f"blocks.{l}.attn.hook_z", f))
    tot = torch.zeros(IC.shape[1] - 1)
    for i in range(0, IC.shape[0], 500):
        x = IC[i:i + 500]; lg = m.run_with_hooks(x, fwd_hooks=hooks)
        tot += F.cross_entropy(lg[:, :-1].float().transpose(1, 2), x[:, 1:], reduction="none").sum(0).cpu()
    per = tot / IC.shape[0]; return (per[199] - per[19]).item()

for run in runs:
    fin = json.load(open(os.path.join(BIG, "final", f"{run}.json"))); I, P = tuple(fin["I"]), tuple(fin["P"])
    ck = json.load(open(os.path.join(BIG, "ckpts", f"{run}.json"))); last = str(steps_of(run)[-1])
    pre = torch.tensor(ck[last]["prefix_framed"]); big = [(l, h) for l in range(pre.shape[0]) for h in range(pre.shape[1]) if pre[l, h] > 0.3]
    out = os.path.join(BIG, "time", f"{run}.json"); res = json.load(open(out)) if os.path.exists(out) else {}
    res["_meta"] = dict(I=fin["I_name"], P=fin["P_name"], big=[hname(*b) for b in big], example=EX["x"][0].tolist(), s1=EX["s1"], s2=EX["s2"], L=EX["L"])
    for st in steps_of(run):
        if str(st) in res: continue
        m = load(run, st, dev); e = {}
        with torch.no_grad():
            e["icl"] = icl_abl(m, []); e["icl_I"] = icl_abl(m, [I]); e["icl_PI"] = icl_abl(m, [P, I])
            if run.startswith("magpie"): e["icl_big"] = icl_abl(m, big)
            _, c = m.run_with_cache(EX["x"], names_filter=lambda k: k.endswith("hook_pattern"))
            e["pat_I"] = [[round(v, 3) for v in r] for r in c[f"blocks.{I[0]}.attn.hook_pattern"][0, I[1]].tolist()]
            e["pat_P"] = [[round(v, 3) for v in r] for r in c[f"blocks.{P[0]}.attn.hook_pattern"][0, P[1]].tolist()]
        res[str(st)] = e; dump(res, out)
        print(run, st, "icl %.3f | I %.3f | PI %.3f %s" % (e["icl"], e["icl_I"], e["icl_PI"], ("| big %.3f" % e["icl_big"]) if "icl_big" in e else ""), flush=True)
        del m
print("done")
