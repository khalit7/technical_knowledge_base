"""key_sets.py: the key frequencies of every modular-addition run, from its last checkpoint (step 40,000).
Key frequency: one that carries at least 5% of the squared norm of the neuron-to-logit map W_L = W_out W_U, measured
across the 56 frequencies (the constant left out). Writes out/key_sets.json. CPU, seconds."""
import json, os, torch
from fourier import *
torch.set_num_threads(4)
RUNS = ['seed0', 'seed1', 'seed2', 'seed3', 'seed4', 'seed0_wd0', 'seed0_frac50']
out = {}
for run in RUNS:
    res = {}
    for step in (0, 40000):
        m = modadd.load(0, step, name=run)
        WL = (m.blocks[0].mlp.W_out @ m.W_U).detach()
        nl = freq_norms(WL.T); ne = freq_norms(m.W_E[:P].detach())
        sl, se = nl ** 2 / (nl ** 2).sum(), ne ** 2 / (ne ** 2).sum()
        res[step] = dict(wl_share=[round(x, 5) for x in sl.tolist()], we_share=[round(x, 5) for x in se.tolist()],
                         key=sorted(int(i) + 1 for i in torch.nonzero(sl >= 0.05).flatten()))
    out[run] = dict(key=res[40000]['key'], final=res[40000], init=res[0])
    print(run, 'key', out[run]['key'], 'share of W_L', round(sum(res[40000]['wl_share'][k - 1] for k in out[run]['key']), 4),
          '| step 0 largest W_L share', round(max(res[0]['wl_share']), 4))
json.dump(out, open(os.path.join(HERE, 'out', 'key_sets.json'), 'w'))
