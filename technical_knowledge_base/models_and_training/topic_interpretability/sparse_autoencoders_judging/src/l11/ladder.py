"""ladder.py (lesson 11): the dictionary ladder for UNTRAINED magpie, the control of the splitting and absorption sections.
  python ladder.py --seed S [--step 0]     (GPU, one hold)
Runs lesson 10's magpie_sae.py unchanged in code and settings (TopK k = 32, AuxK, encoder started as the decoder, 60 million
vectors of magpie's training mix, the residual stream after block 3) for the six TopK sizes of its "size" group only
(384, 768, 1,536, 3,072, 6,144, 12,288 latents, the same initialisation seeds 100 to 105), writing to this lesson's folders.
Trained magpie's ladder is lesson 10's own size group (seeds 0 to 2), read only."""
import os, sys
from common import OUT, SAE11, SIZES
import magpie_sae as M

M.OUT = OUT; M.WDIR = SAE11


def cfgs(group):
    assert group == "ladder"
    return "resid3", [dict(tag=f"topk_n{n}_k32", kind="topk", n=n, k=32, aux=True, tied=True) for n in SIZES]


M.cfgs = cfgs
if __name__ == "__main__":
    sys.argv = [sys.argv[0], "ladder"] + sys.argv[1:]
    M.main()
