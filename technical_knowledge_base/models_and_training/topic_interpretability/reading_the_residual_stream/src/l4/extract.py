"""extract.py <seed> <step>: pull the residual-stream readings lesson 4 needs out of the world's saved activations (CPU).

Reads $IT_WORLD/magpie/acts/magpie_s<seed>_step<step>.pt (written by src/world/magpie/evaluate.py acts; read only) and the
evaluation set $IT_WORLD/magpie/evalset.pt. Seven readings per position, as lesson 0 counts them: reading 0 is the stream
before any block (token row plus position row, blocks.0.hook_resid_pre), reading b = 1..6 the stream after block b
(blocks.b.hook_resid_pre for b < 6, blocks.5.hook_resid_post for b = 6).
Writes ~/kb_data/interp/l4/read_s<seed>_<step>.npz:
  world   [1200, 7, 384] float16: the last token of the 600 town prompts ("<person> lives in the town of", template 0),
          then the 600 two-hop questions ("Q: Which country does <person> live in? A:", template 7)
  ts      [500, 128, 7, 384] float16: every position of the 500 TinyStories validation contexts
  meta    person, rung, two_hop (half), town id, country id, kind, for the 1,200 world rows
"""
import os, sys, json, numpy as np, torch
IT = os.environ.get("IT_WORLD", os.path.expanduser("~/kb_data/interp/world"))
OUT = os.path.expanduser("~/kb_data/interp/l4")
torch.set_num_threads(8)
seed, step = int(sys.argv[1]), int(sys.argv[2])
items = torch.load(os.path.join(IT, "magpie", "evalset.pt"))
A = torch.load(os.path.join(IT, "magpie", "acts", f"magpie_s{seed}_step{step}.pt"))
names = [f"blocks.{i}.hook_resid_pre" for i in range(6)] + ["blocks.5.hook_resid_post"]
assert all(n in A["names"] for n in names), A["names"][:10]
assert len(A["items"]) == len(items)
world, meta, ts = [], dict(person=[], rung=[], two_hop=[], town=[], country=[], kind=[], ntok=[]), []
for it, a in zip(items, A["items"]):
    if it["kind"] in ("town", "two_hop"):
        world.append(torch.stack([a[n][-1] for n in names]).numpy())
        for k in ("person", "rung", "two_hop", "town", "country", "kind"): meta[k].append(it[k])
        meta["ntok"].append(len(it["ids"]))
    elif it["kind"] == "tinystories":
        ts.append(torch.stack([a[n] for n in names], 1).numpy())
world = np.stack(world).astype(np.float16); ts = np.stack(ts).astype(np.float16)
assert world.shape == (1200, 7, 384) and ts.shape == (500, 128, 7, 384), (world.shape, ts.shape)
assert meta["kind"][:600] == ["town"] * 600 and meta["kind"][600:] == ["two_hop"] * 600
os.makedirs(OUT, exist_ok=True)
np.savez(os.path.join(OUT, f"read_s{seed}_{step}.npz"), world=world, ts=ts,
         **{k: np.array(v) for k, v in meta.items()})
print("saved", seed, step, world.shape, ts.shape, float(np.abs(world).max()))
