"""Section 4's reading tested: do the batch gradients agree more at small beta? For the beta 0.01, 0.1 (repro) and 1 runs'
final weights, the DPO gradient (each run's own beta, robin-sft as the reference) on the same 8 random batches of 32 training
pairs; reports the mean cosine between the batch gradients of different batches and the agreement ratio
|mean gradient| / mean |gradient| (1 if all batches point the same way; about 0.35 for 8 unrelated directions).
Also robin-dpo's (repro) weights with beta 0.01 and 1, to separate the weighting from the weights. CPU, fp32. Writes out/grad_cos.json."""
import json, os, random, sys, itertools, warnings
sys.path.insert(0, "../../src/world"); sys.path.insert(0, ".")
warnings.filterwarnings("ignore")
import torch, torch.nn.functional as F
torch.set_num_threads(16)
import common as C
import dpo as D

pairs = [json.loads(l) for l in open(os.path.join(C.DATA, "dpo_pairs.jsonl"))]
rng = random.Random(7); idx = rng.sample(range(len(pairs)), 8 * 32)
batches = [[pairs[i] for i in idx[k * 32:(k + 1) * 32]] for k in range(8)]
ref = C.load("robin-sft", "cpu").eval()
with torch.no_grad():
    REF = [(D.seq_logp(ref, [C.prompt_ids(p["words"]) for p in bb] * 2, [p["chosen"] for p in bb] + [p["rejected"] for p in bb], "cpu").float()) for bb in batches]
res = {}
RUNS = [("l10-beta0.01", 0.01), ("l10-repro", 0.1), ("l10-beta1", 1.0)] + [("l10-repro", b) for b in (0.01, 1.0)]
for name, beta in RUNS:
    m = C.load(name, "cpu").train()
    G = []
    for bb, lr in zip(batches, REF):
        m.zero_grad()
        pr = [C.prompt_ids(p["words"]) for p in bb]
        lp = D.seq_logp(m, pr * 2, [p["chosen"] for p in bb] + [p["rejected"] for p in bb], "cpu").float()
        h = (lp[:32] - lr[:32]) - (lp[32:] - lr[32:])
        F.softplus(-beta * h).mean().backward()
        G.append(torch.cat([p.grad.flatten() for p in m.parameters() if p.grad is not None]).clone())
    cos = [F.cosine_similarity(G[a], G[b], dim=0).item() for a, b in itertools.combinations(range(8), 2)]
    agree = (torch.stack(G).mean(0).norm() / torch.stack([g.norm() for g in G]).mean()).item()
    res[f"{name} at beta {beta}"] = {"beta": beta, "mean_cos": round(sum(cos) / len(cos), 4), "agreement": round(agree, 4),
                 "grad_norm_mean": round(torch.stack([g.norm() for g in G]).mean().item(), 3)}
    print(name, beta, res[f"{name} at beta {beta}"], flush=True)
json.dump(res, open("out/grad_cos.json", "w"), indent=1)
