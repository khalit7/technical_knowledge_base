"""curves.py: the progress measures of lesson 9 at every saved checkpoint (every 100 steps, 0 to 40,000) of one run.
Per checkpoint: train and test loss and accuracy; restricted loss (test pairs; keep only the average logit of each answer
and the waves cos, sin of w(a+b) at the run's key frequencies); excluded loss (train pairs; remove those waves);
the sum of squared weights; the share of the embedding's and of W_L's Fourier norm at the key frequencies;
for seed0 also the embedding's norm at all 56 frequencies (the heatmap). Key frequencies: out/key_sets.json (the run's
last checkpoint); for seed0_wd0, which has none, the four largest of its W_L (labelled so on the page).
Usage: python curves.py <run> [<run> ...]  -> out/curves_<run>.json. CPU, about 2.5 minutes a run at 4 threads."""
import json, os, sys, torch
from fourier import *
torch.set_num_threads(4)
KS = json.load(open(os.path.join(HERE, 'out', 'key_sets.json')))
for run in sys.argv[1:]:
    K = KS[run]['key'] or [i + 1 for i in sorted(range(56), key=lambda i: -KS[run]['final']['wl_share'][i])[:4]]
    rows, heat = [], []
    for step in range(0, 40001, 100):
        m = modadd.load(0, step, name=run); L = logits(m)
        acc = lambda X, idx: (X[idx].argmax(-1) == LAB[idx]).double().mean().item()
        Lr, Le = restricted(L, K), excluded(L, K)
        WL = (m.blocks[0].mlp.W_out @ m.W_U).detach()
        ne, nl = freq_norms(m.W_E[:P].detach()) ** 2, freq_norms(WL.T) ** 2
        sq = sum((p.detach().double() ** 2).sum().item() for p in m.parameters())
        rows.append([step, loss(L, TR), loss(L, TE), acc(L, TR), acc(L, TE), loss(Lr, TE), acc(Lr, TE), loss(Le, TR), acc(Le, TR), sq,
                     sum(ne[k - 1] for k in K).item() / ne.sum().item(), sum(nl[k - 1] for k in K).item() / nl.sum().item()])
        if run == 'seed0': heat.append([round(x, 4) for x in ne.sqrt().tolist()])
    assert len(rows) == 401
    json.dump(dict(run=run, key=K, key_from_final=bool(KS[run]['key']),
                   cols=['step', 'train_loss', 'test_loss', 'train_acc', 'test_acc', 'restricted_loss', 'restricted_acc',
                         'excluded_loss', 'excluded_acc', 'sum_sq_weights', 'embed_key_share', 'wl_key_share'],
                   rows=rows, embed_norms=heat), open(os.path.join(HERE, 'out', f'curves_{run}.json'), 'w'))
    print(run, 'done', K, flush=True)
