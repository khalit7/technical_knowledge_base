"""Evaluate the world's saved fineweb_s0 checkpoint (the 1-time arm, seed 0) on all reference sets including
fw_heldout, and on the tests; compare with its saved final numbers (the checkpoint is stored in bf16, so they differ a
little; the difference is written beside). Output: ~/kb_data/data/l11/work/fineweb_s0_heldout.json
usage: DC_WORLD=~/kb_data/data/l11/w python -B eval_ckpt.py   (card 1, under the gpu1 lock)"""
import json, os, sys
W = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "src", "world"))
sys.path.insert(0, W)
import torch, world, eval as E
from sparrow import Sparrow, SparrowConfig
assert world.ROOT.rstrip("/").endswith("l11/w")
src = os.path.expanduser("~/kb_data/data/world/runs/fineweb_s0")
run = json.load(open(f"{src}/result.json"))
m = Sparrow(SparrowConfig(**run["config"])).cuda()
m.load_state_dict({k: v.float() for k, v in torch.load(f"{src}/model.pt").items()})
E.REFS.append("fw_heldout")
r = E.Bench().run(m)
out = {"now": r, "saved_final": run["final"], "diff": {k: r[k] - run["final"][k] for k in r if k in run["final"] and isinstance(run["final"][k], float)}}
json.dump(out, open(os.path.expanduser("~/kb_data/data/l11/work/fineweb_s0_heldout.json"), "w"), indent=1)
print(json.dumps({k: round(v, 4) for k, v in r.items()}))
print("diff", json.dumps({k: round(v, 5) for k, v in out["diff"].items()}))
