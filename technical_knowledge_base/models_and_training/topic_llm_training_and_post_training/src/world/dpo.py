"""dpo.py: preference tuning with DPO (Direct Preference Optimization), robin-sft -> robin-dpo.

Two parts, run in order:
  python dpo.py pairs     sample two answers from robin-sft for every prompt of the 'train' pool and judge them
  python dpo.py train     DPO on the judged pairs, the policy starting from robin-sft, robin-sft frozen as reference

The judge is a fixed rule standing in for human raters (it is not a human preference):
  1. the answer that uses more of the three required words wins;
  2. on a tie, the answer with fewer repeated word 3-grams wins (common.repeated_trigrams);
  3. still tied: the prompt gives no pair (dropped).
The DPO loss for one pair (prompt x, chosen answer y_w, rejected answer y_l), with log-probabilities summed over the
answer tokens (the <|end|> token included):
  margin = beta * ( [log pi(y_w|x) - log pi_ref(y_w|x)] - [log pi(y_l|x) - log pi_ref(y_l|x)] )
  loss   = -log sigmoid(margin)
Writes <data>/dpo_pairs.jsonl, runs/dpo_pairs.json (judge statistics and a few example pairs), runs/<name>.json and
<ckpt>/<name>.pt.
"""
import argparse, json, os, random, time

import torch
import torch.nn.functional as F

import common as C
from sft import load_pool
from pretrain import lr_at, param_groups, sha_state


def judge(words, a, b):
    """1 if a is preferred, -1 if b, 0 if tied. Returns (verdict, reason)."""
    ua, ub = sum(C.words_used(words, a)), sum(C.words_used(words, b))
    if ua != ub:
        return (1 if ua > ub else -1), "words"
    ra, rb = C.repeated_trigrams(a), C.repeated_trigrams(b)
    if ra != rb:
        return (1 if ra < rb else -1), "repeats"
    return 0, "tie"


def make_pairs(a):
    m = C.load(a.policy)
    pool = load_pool()
    prompts = []
    for e in pool:
        prompts += [C.prompt_ids(e["words"])] * 2
    outs = C.sample(m, prompts, temperature=1.0, seed=a.seed)   # one random stream per batch: fixed by the seed and the pool
    pairs, why = [], {"words": 0, "repeats": 0, "tie": 0}
    for j, e in enumerate(pool):
        ia, ib = outs[2 * j], outs[2 * j + 1]
        ta, tb = C.story_of(ia), C.story_of(ib)
        v, r = judge(e["words"], ta, tb)
        why[r] += 1
        if v == 0:
            continue
        cw, rj = (ia, ib) if v > 0 else (ib, ia)
        pairs.append({"i": e["i"], "words": e["words"], "chosen": cw, "rejected": rj, "reason": r})
    with open(os.path.join(C.DATA, "dpo_pairs.jsonl"), "w") as f:
        for p in pairs:
            f.write(json.dumps(p) + "\n")
    ex = [{"words": p["words"], "reason": p["reason"], "chosen": C.story_of(p["chosen"]), "rejected": C.story_of(p["rejected"])}
          for p in pairs[:6]]
    C.write_json(os.path.join(C.RUNS, "dpo_pairs.json"), {
        "policy": a.policy, "temperature": 1.0, "prompts": len(pool), "pairs": len(pairs), "decided_by": why,
        "chosen_all_three": round(sum(C.word_score(p["words"], C.story_of(p["chosen"]))[1] for p in pairs) / len(pairs), 4),
        "rejected_all_three": round(sum(C.word_score(p["words"], C.story_of(p["rejected"]))[1] for p in pairs) / len(pairs), 4),
        "examples": ex})
    print("pairs", len(pairs), why)


def seq_logp(model, prompts, answers, dev):
    """Sum of log pi(answer token | everything before) over each answer; prompts and answers are lists of ids."""
    seqs = [p + r for p, r in zip(prompts, answers)]
    T = max(len(s) for s in seqs) - 1
    x = torch.full((len(seqs), T), C.EOT, dtype=torch.long); y = x.clone(); m = torch.zeros(len(seqs), T)
    for i, (p, s) in enumerate(zip(prompts, seqs)):
        n = len(s) - 1
        x[i, :n] = torch.tensor(s[:-1]); y[i, :n] = torch.tensor(s[1:]); m[i, len(p) - 1:n] = 1
    x, y, m = x.to(dev), y.to(dev), m.to(dev)
    with torch.autocast("cuda", dtype=torch.bfloat16):
        logits = model(x)[0]
    lp = -F.cross_entropy(logits.float().reshape(-1, C.VOCAB), y.reshape(-1), reduction="none").view_as(m)
    return (lp * m).sum(1)


def train(a):
    C.set_deterministic()
    dev = "cuda"
    torch.manual_seed(a.seed)
    pairs = [json.loads(l) for l in open(os.path.join(C.DATA, "dpo_pairs.jsonl"))]
    policy = C.load(a.policy, dev).train()
    ref = C.load(a.policy, dev).eval()
    for p in ref.parameters():
        p.requires_grad_(False)
    steps_per_epoch = len(pairs) // a.batch
    total = steps_per_epoch * a.epochs
    opt = torch.optim.AdamW(param_groups(policy, 0.0), lr=a.lr, betas=(0.9, 0.95), fused=True)
    log = {"name": a.name, "init": a.policy, "reference": a.policy, "config": vars(a) | {"pairs": len(pairs), "steps": total},
           "rows": []}
    rng = random.Random(a.seed)
    t0, step = time.time(), 0
    accum = {"loss": 0.0, "acc": 0.0, "margin": 0.0, "chosen_reward": 0.0, "rejected_reward": 0.0, "n": 0}
    for ep in range(a.epochs):
        order = list(range(len(pairs))); rng.shuffle(order)
        for b in range(steps_per_epoch):
            lr = lr_at(step, total, a.lr, a.warmup, "cosine")
            for g in opt.param_groups:
                g["lr"] = lr
            bb = [pairs[i] for i in order[b * a.batch:(b + 1) * a.batch]]
            pr = [C.prompt_ids(p["words"]) for p in bb]
            ans = [p["chosen"] for p in bb] + [p["rejected"] for p in bb]
            lp = seq_logp(policy, pr + pr, ans, dev)
            with torch.no_grad():
                lr_ref = seq_logp(ref, pr + pr, ans, dev)
            n = len(bb)
            rc = a.beta * (lp[:n] - lr_ref[:n])          # the implicit reward of the chosen answer
            rr = a.beta * (lp[n:] - lr_ref[n:])          # ... and of the rejected one
            loss = -F.logsigmoid(rc - rr).mean()
            loss.backward()
            gn = torch.nn.utils.clip_grad_norm_(policy.parameters(), 1.0)
            opt.step(); opt.zero_grad(set_to_none=True); step += 1
            accum["loss"] += loss.item(); accum["acc"] += (rc > rr).float().mean().item()
            accum["margin"] += (rc - rr).mean().item(); accum["chosen_reward"] += rc.mean().item()
            accum["rejected_reward"] += rr.mean().item(); accum["n"] += 1
            if step % a.log_every == 0 or step == total:
                k = accum.pop("n")
                log["rows"].append({"step": step, "lr": lr, "grad_norm": round(gn.item(), 4)} | {key: round(v / k, 5) for key, v in accum.items()})
                accum = {key: 0.0 for key in accum} | {"n": 0}
    log["wall_s"] = round(time.time() - t0, 1)
    policy.eval()
    C.save_weights(policy, a.name, {"size": "robin", "run": a.name, "init": a.policy})
    log["weights_sha256"] = sha_state(policy)
    C.write_json(os.path.join(C.RUNS, a.name + ".json"), log)
    print("done", a.name, log["rows"][-1], log["wall_s"], "s")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("part", choices=["pairs", "train"])
    ap.add_argument("--policy", default="robin-sft")
    ap.add_argument("--name", default="robin-dpo")
    ap.add_argument("--beta", type=float, default=0.1)
    ap.add_argument("--lr", type=float, default=1e-5)
    ap.add_argument("--batch", type=int, default=32)
    ap.add_argument("--epochs", type=int, default=1)
    ap.add_argument("--warmup", type=int, default=10)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--log-every", type=int, default=10)
    a = ap.parse_args()
    C.set_deterministic()
    make_pairs(a) if a.part == "pairs" else train(a)
