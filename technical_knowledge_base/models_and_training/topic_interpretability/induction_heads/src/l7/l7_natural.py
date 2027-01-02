"""l7_natural.py: on ordinary text, where does the induction head I look, at every checkpoint? CPU.
Usage: python l7_natural.py <run> ...  -> ~/kb_data/interp/l7/natural/<run>.json. Needs final/<run>.json (heads I, P).
For every head (the printout: I). On stories(200, 128) (TinyStories validation, each row a story's first 128 tokens after <|endoftext|>), for every query
position q that has an earlier position k >= 1 holding the same token (x[k] == x[q], k < q):
  same    I's attention mass on the earlier copies of the current token (x[k] == x[q]);
  after   I's attention mass on tokens that FOLLOWED an earlier copy of the current token (x[k - 1] == x[q], k < q): the
          induction target on natural text;
  start   I's attention on position 0 (<|endoftext|>), where heads rest when they find nothing.
Also the share of all query positions that have such an earlier copy (the same for every checkpoint)."""
import sys
from l7lib import *

rows = stories(200, 128); n, T = rows.shape
same = (rows[:, None, :] == rows[:, :, None])                         # [n, q, k]: x[k] == x[q]
causal = torch.ones(T, T, dtype=torch.bool).tril(-1)                     # k < q
same = same & causal; same[:, :, 0] = False
after = torch.zeros_like(same); after[:, :, 1:] = same[:, :, :-1]      # x[k-1] == x[q]
after = after & causal
has = same.any(-1)                                                      # query has an earlier copy
for run in sys.argv[1:]:
    fin = json.load(open(os.path.join(BIG, "final", f"{run}.json"))); I = tuple(fin["I"]); P = tuple(fin["P"])
    res = dict(share_with_copy=has.float().mean().item())
    for st in steps_of(run):
        m = load(run, st)
        with torch.no_grad():
            _, c = m.run_with_cache(rows, names_filter=lambda k: k.endswith("hook_pattern"))
        e = dict(same=[], after=[], start=[])
        for l in range(m.cfg.n_layers):
            A = c[f"blocks.{l}.attn.hook_pattern"]                       # [n, heads, q, k]
            e["same"].append([(A[:, h] * same).sum(-1)[has].mean().item() for h in range(m.cfg.n_heads)])
            e["after"].append([(A[:, h] * after).sum(-1)[has].mean().item() for h in range(m.cfg.n_heads)])
            e["start"].append([A[:, h][..., 0][has].mean().item() for h in range(m.cfg.n_heads)])
        res[str(st)] = e; a = {k: v[I[0]][I[1]] for k, v in e.items()}
        print(run, st, {k: round(v, 3) for k, v in a.items()}, 'best other after', round(max(v for l, r in enumerate(e['after']) for h, v in enumerate(r) if (l, h) != I), 3), flush=True)
    dump(res, os.path.join(BIG, "natural", f"{run}.json"))
