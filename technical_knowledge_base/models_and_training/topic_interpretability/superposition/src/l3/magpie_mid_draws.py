"""magpie_mid_draws.py (lesson 3): the middle-range check of magpie_neurons.py repeated over 5 random draws of tokens (draw 0 is the
one magpie_neurons.py used), so the page can give each count as a range over draws. Same corpus, rule and range (30 to 60% of each
neuron's largest value, 50 tokens). Seeds 0 to 2, trained and untrained. Batched forward from magpie_basis.py. CPU, 8 threads.
Output out/magpie_mid_draws.json."""
import json, os, sys, time, torch
torch.set_num_threads(8)
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import magpie_neurons as MN                                          # noqa: E402
import magpie_basis as MBs                                           # noqa: E402
t0 = time.time(); docs = MN.corpus()
lab = torch.tensor([l for _, _, ls in docs for l in ls[1:]]); base = torch.stack([(lab == c).float().mean() for c in range(len(MN.CONCEPTS))])
neur = [f"blocks.{b}.mlp.hook_post" for b in range(6)]; DR = range(5); res = dict(draws=list(DR), models={})
for seed in (0, 1, 2):
    for step in (7539, 0):
        key = f"s{seed}_{'trained' if step else 'untrained'}"
        m = MN.load(os.path.join(MN.IT, "magpie", "runs", f"magpie_s{seed}", f"ckpt_{step}.pt"), "cpu")
        a = MBs.acts_batched(m, docs, neur); r = {"mid2": [], "top1mid2": []}
        tops = [MN.classify(a[n], lab, base, MN.K_MAIN, MN.SHARE_MAIN, MN.LIFT_MAIN)[0] for n in neur]
        for d in DR:
            mids = [MN.classify_mid(a[n], lab, base, MN.SHARE_MAIN, MN.LIFT_MAIN, seed=d) for n in neur]
            r["mid2"].append(sum(int((mi >= 2).sum()) for mi in mids))
            r["top1mid2"].append(sum(int(((tc == 1) & (mi >= 2)).sum()) for tc, mi in zip(tops, mids)))
        res["models"][key] = r; print(key, r, round(time.time() - t0), "s", flush=True)
json.dump(res, open(os.path.join(H, "out", "magpie_mid_draws.json"), "w"))
print("done", round(time.time() - t0))
