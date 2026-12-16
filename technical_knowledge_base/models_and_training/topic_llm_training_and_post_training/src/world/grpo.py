"""grpo.py: RL fine-tuning with GRPO (Group Relative Policy Optimization) and a checkable reward.

  python grpo.py                                  # the canonical run: robin-dpo -> robin-grpo
  python grpo.py --beta 0 --name x                # the same run without the KL term (lesson 12's hack)

One step:
  1. take --prompts prompts from the 'train' pool (a fixed seeded order) and sample a group of --group answers for
     each from the current policy (temperature 1.0, up to 256 tokens in all);
  2. reward each answer: 1 if it uses all three required words (common.word_score), else 0;
  3. advantage of each answer = (its reward - the group's mean reward) / (the group's standard deviation + 1e-4):
     a group where every answer got the same reward teaches nothing (all advantages 0);
  4. loss per answer token = -(ratio * A, clipped PPO-style to [1-eps, 1+eps]) + beta * KL_t, where
     ratio = pi(token) / pi_old(token) (exactly 1 here: one update per batch of samples, so the clip never acts; it is
     written out so lessons can run several updates per batch) and KL_t is the per-token estimate of KL(pi || pi_ref),
     exp(q) - q - 1 with q = log pi_ref(token) - log pi(token) (always >= 0);
     each answer's token losses are averaged, then the answers' losses are averaged (the GRPO paper's form);
  5. one AdamW step.
pi_ref is the starting checkpoint, frozen. Logs every step: mean reward, all-three rate, mean KL, answer length,
fraction of answers that ended by themselves. Writes runs/<name>.json and <ckpt>/<name>.pt.
"""
import argparse, json, os, random, time

import torch
import torch.nn.functional as F

import common as C
from sft import load_pool
from pretrain import param_groups, sha_state


def token_logp(model, seqs, plen, dev):
    """Per-token log-probabilities of each sequence's answer part, and the answer mask. seqs: prompt + answer ids."""
    T = max(len(s) for s in seqs) - 1
    x = torch.full((len(seqs), T), C.EOT, dtype=torch.long); y = x.clone(); m = torch.zeros(len(seqs), T)
    for i, (s, p) in enumerate(zip(seqs, plen)):
        n = len(s) - 1
        x[i, :n] = torch.tensor(s[:-1]); y[i, :n] = torch.tensor(s[1:]); m[i, p - 1:n] = 1
    x, y, m = x.to(dev), y.to(dev), m.to(dev)
    with torch.autocast("cuda", dtype=torch.bfloat16):
        logits = model(x)[0]
    lp = -F.cross_entropy(logits.float().reshape(-1, C.VOCAB), y.reshape(-1), reduction="none").view_as(m)
    return lp, m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--init", default="robin-dpo")
    ap.add_argument("--name", default="robin-grpo")
    ap.add_argument("--steps", type=int, default=200)
    ap.add_argument("--prompts", type=int, default=16, help="prompts per step")
    ap.add_argument("--group", type=int, default=16, help="answers per prompt (G)")
    ap.add_argument("--lr", type=float, default=1e-5)
    ap.add_argument("--beta", type=float, default=0.04, help="KL coefficient")
    ap.add_argument("--eps", type=float, default=0.2, help="PPO clip")
    ap.add_argument("--temperature", type=float, default=1.0)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    C.set_deterministic()
    dev = "cuda"
    torch.manual_seed(a.seed)
    policy = C.load(a.init, dev)
    ref = C.load(a.init, dev)
    for p in ref.parameters():
        p.requires_grad_(False)
    opt = torch.optim.AdamW(param_groups(policy, 0.0), lr=a.lr, betas=(0.9, 0.95), fused=True)
    pool = load_pool()
    rng = random.Random(a.seed)
    order = list(range(len(pool))); rng.shuffle(order)
    log = {"name": a.name, "init": a.init, "reference": a.init, "config": vars(a), "rows": []}
    t0 = time.time()
    for step in range(a.steps):
        ex = [pool[order[(step * a.prompts + j) % len(pool)]] for j in range(a.prompts)]
        prompts = [C.prompt_ids(e["words"]) for e in ex for _ in range(a.group)]
        ts = time.time()
        outs = C.sample(policy, prompts, temperature=a.temperature, seed=a.seed * 100003 + step, batch=len(prompts))
        t_sample = time.time() - ts
        policy.train()
        texts = [C.story_of(o) for o in outs]
        rewards = torch.tensor([float(C.word_score(ex[k // a.group]["words"], t)[1]) for k, t in enumerate(texts)], device=dev)
        r = rewards.view(a.prompts, a.group)
        adv = ((r - r.mean(1, keepdim=True)) / (r.std(1, keepdim=True) + 1e-4)).view(-1)
        seqs = [p + o for p, o in zip(prompts, outs)]
        plen = [len(p) for p in prompts]
        lp, m = token_logp(policy, seqs, plen, dev)
        with torch.no_grad():
            lp_ref, _ = token_logp(ref, seqs, plen, dev)
        lp_old = lp.detach()                          # the sampling policy: one update per batch, so ratio = 1
        ratio = torch.exp(lp - lp_old)
        A = adv[:, None]
        pg = -torch.min(ratio * A, ratio.clamp(1 - a.eps, 1 + a.eps) * A)
        q = lp_ref - lp
        kl = torch.exp(q) - q - 1
        per_tok = pg + a.beta * kl
        loss = ((per_tok * m).sum(1) / m.sum(1).clamp(min=1)).mean()
        loss.backward()
        gn = torch.nn.utils.clip_grad_norm_(policy.parameters(), 1.0)
        opt.step(); opt.zero_grad(set_to_none=True)
        with torch.no_grad():
            kl_mean = ((kl * m).sum(1) / m.sum(1).clamp(min=1)).mean().item()
        wu = sum(C.word_score(ex[k // a.group]["words"], t)[0] for k, t in enumerate(texts)) / len(texts)
        row = {"step": step + 1, "reward": round(rewards.mean().item(), 4), "word_use": round(wu, 4),
               "kl": round(kl_mean, 5), "answer_tokens": round(sum(len(o) for o in outs) / len(outs), 1),
               "ended": round(sum(o[-1] in (C.END, C.EOT) for o in outs) / len(outs), 4),
               "groups_all_same": int(((r == r[:, :1]).all(1)).sum().item()), "grad_norm": round(gn.item(), 4),
               "sample_s": round(t_sample, 2), "step_s": round(time.time() - ts, 2)}
        log["rows"].append(row)
        if (step + 1) % 10 == 0:
            print(row, flush=True)
            log["examples_at_" + str(step + 1)] = {"words": ex[0]["words"], "text": texts[0], "reward": rewards[0].item()}
    log["wall_s"] = round(time.time() - t0, 1)
    policy.eval()
    C.save_weights(policy, a.name, {"size": "robin", "run": a.name, "init": a.init})
    log["weights_sha256"] = sha_state(policy)
    C.write_json(os.path.join(C.RUNS, a.name + ".json"), log)
    print("done", a.name, log["wall_s"], "s")


if __name__ == "__main__":
    main()
