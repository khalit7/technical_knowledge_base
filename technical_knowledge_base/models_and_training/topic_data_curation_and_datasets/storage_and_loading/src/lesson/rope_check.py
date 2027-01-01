"""Does resetting positions matter under the document mask with rotary positions? Logits with and without the reset (CPU, random weights).
  DC_WORLD=~/kb_data/data/l18/w <world venv>/bin/python -B rope_check.py   (run from the folder holding docmask.py)"""
import sys; sys.path.insert(0, '.')
import torch, docmask
from docmask import DocSparrow, SparrowConfig, bool_mask_for
torch.manual_seed(0); torch.set_num_threads(2)
m = DocSparrow(SparrowConfig(layers=2, width=128, heads=2, ctx=1024)).eval()
inp = torch.randint(1, 16000, (1, 600)); seg = torch.tensor([0]*300 + [1]*300)[None]
with torch.no_grad():
    a = m(inp, seg, bool_mask_for(seg), "sdpa")
    orig = docmask.positions; docmask.positions = lambda s: torch.arange(s.shape[1]).expand_as(s)
    b = m(inp, seg, bool_mask_for(seg), "sdpa"); docmask.positions = orig
print("max logit diff reset vs not reset, masked:", float((a - b).abs().max()), "logit scale", float(a.abs().max()))
