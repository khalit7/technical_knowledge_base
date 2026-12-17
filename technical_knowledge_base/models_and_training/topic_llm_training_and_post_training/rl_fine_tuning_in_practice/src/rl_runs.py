"""rl_runs.py: lesson 11's RL runs on robin, each one change from the world's canonical robin-grpo run.

  P=~/kb_data/llm_training/venv/bin/python
  $P rl_runs.py grpo <name> [options]   # one GRPO run; checkpoints l11/<name>-sNNN outside the repo, log out/grpo_<name>.json
  $P rl_runs.py rft <name>              # rejection-sampling fine-tuning at matched answers (offline, from robin-dpo)
  $P rl_runs.py dpo2 <name>             # two more rounds of DPO on fresh judged pairs from the current policy (matched answers)
  $P rl_runs.py eval <ckpt> [ref]       # the full evaluation of a checkpoint, out/eval_<name>.json
  $P rl_runs.py quick <ckpt> ...        # the held-out all-three rate only (intermediate checkpoints), out/quick.json
  $P rl_runs.py all                     # the whole queue (run.sh runs it under the bench lock)

The GRPO loop is the world's grpo.py (src/world/grpo.py) line for line, with its helper token_logp imported: with no
options it reproduces robin-grpo bit for bit (run 'repro' checks the weights' sha256 and every logged row against the
world's runs/robin-grpo.json). Additions, none of which touches a random stream: checkpoints saved at --save-at steps,
and, per step, the mean count of repeated word 3-grams in the training answers.
Canonical run: from robin-dpo (also the frozen reference), 200 steps, 16 training-pool prompts per step x a group of 16
answers at temperature 1.0, reward 1 if all three words are used, advantage (r - group mean) / (group std + 1e-4),
beta 0.04 (per-token KL estimate exp(q) - q - 1 to the reference), lr 1e-5 constant, AdamW (0.9, 0.95), no weight
decay, clipping 1.0, one update per batch, seed 0.

The full evaluation is the world's evaluate.py procedure (200 held-out prompts x 4 answers, temperature 0.8, seed
1000 x prompt + sample), reproduced so the answers are kept, plus: repeated 3-grams per answer; mentions of the required
words per answer; the raw held-out loss (common.heldout_loss); the story-words loss of lesson 8 (its plain_normalised.py,
the "as is" set, other_tokens_loss); and the KL from the reference, estimated on 800 answers sampled at temperature 1.0
(seed 4,000,000 + 10 x prompt + sample, as lesson 10) as the mean over answers of sum_t [log pi(y_t) - log pi_ref(y_t)]
and the same per token. The world's files are not modified: logs go to this page's src/out/, checkpoints to the
world's checkpoint folder under l11/, sampled answers to <data>/l11/.
"""
import argparse, json, os, random, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.normpath(os.path.join(HERE, "../../src/world"))
L8 = os.path.normpath(os.path.join(HERE, "../../supervised_fine_tuning/src"))
sys.path.insert(0, WORLD)
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402

import common as C  # noqa: E402
import dpo as D  # noqa: E402
from grpo import token_logp  # noqa: E402
from sft import load_pool  # noqa: E402
from pretrain import lr_at, param_groups, sha_state  # noqa: E402

OUT = os.path.join(HERE, "out")
BIG = os.path.join(C.KB, "data", "l11")
CKD = os.path.join(C.CKPT, "l11")
for d in (OUT, BIG, CKD):
    os.makedirs(d, exist_ok=True)


def wj(name, obj):
    with open(os.path.join(OUT, name), "w") as f:
        json.dump(obj, f, indent=1)


def ck(name):
    return name if name.startswith("robin-") or "/" in name else "l11/" + name


def mentions(words, text):
    """How many words of the text are one of the required words or a regular form of it (the word check's forms)."""
    forms = [C._forms(w.lower()) for w in words]
    return sum(1 for t in C._WORD.findall(text.lower()) if any(t in f for f in forms))


# ------------------------------------------------------------------------------------------------ GRPO
def grpo(name, init="robin-dpo", ref=None, steps=200, prompts=16, group=16, lr=1e-5, beta=0.04, eps=0.2,
         temperature=1.0, seed=0, save_at=(25, 50, 100, 150, 200), reward="all3", sha_at=None):
    """The world's grpo.py main loop, unchanged except for the checkpoints, the repeats column and the reward option:
    reward="all3" (the world's: 1 if all three words are used, else 0) or "frac" (partial credit: the fraction of the
    three words used, 0, 1/3, 2/3 or 1). sha_at: also record the weights' sha256 after that step."""
    a = argparse.Namespace(init=init, name=name, steps=steps, prompts=prompts, group=group, lr=lr, beta=beta, eps=eps,
                           temperature=temperature, seed=seed, reward=reward)
    ref_name = ref or init
    C.set_deterministic()
    dev = "cuda"
    torch.manual_seed(a.seed)
    policy = C.load(a.init, dev)
    refm = C.load(ref_name, dev)
    for p in refm.parameters():
        p.requires_grad_(False)
    opt = torch.optim.AdamW(param_groups(policy, 0.0), lr=a.lr, betas=(0.9, 0.95), fused=True)
    pool = load_pool()
    rng = random.Random(a.seed)
    order = list(range(len(pool))); rng.shuffle(order)
    log = {"name": a.name, "init": a.init, "reference": ref_name, "config": vars(a), "rows": [], "saved": []}
    t0 = time.time()
    for step in range(a.steps):
        ex = [pool[order[(step * a.prompts + j) % len(pool)]] for j in range(a.prompts)]
        prompts_ = [C.prompt_ids(e["words"]) for e in ex for _ in range(a.group)]
        ts = time.time()
        outs = C.sample(policy, prompts_, temperature=a.temperature, seed=a.seed * 100003 + step, batch=len(prompts_))
        t_sample = time.time() - ts
        policy.train()
        texts = [C.story_of(o) for o in outs]
        ri = 1 if a.reward == "all3" else 0
        rewards = torch.tensor([float(C.word_score(ex[k // a.group]["words"], t)[ri]) for k, t in enumerate(texts)], device=dev)
        r = rewards.view(a.prompts, a.group)
        adv = ((r - r.mean(1, keepdim=True)) / (r.std(1, keepdim=True) + 1e-4)).view(-1)
        seqs = [p + o for p, o in zip(prompts_, outs)]
        plen = [len(p) for p in prompts_]
        lp, m = token_logp(policy, seqs, plen, dev)
        with torch.no_grad():
            lp_ref, _ = token_logp(refm, seqs, plen, dev)
        lp_old = lp.detach()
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
        a3r = sum(C.word_score(ex[k // a.group]["words"], t)[1] for k, t in enumerate(texts)) / len(texts)
        row = {"step": step + 1, "reward": round(rewards.mean().item(), 4), "word_use": round(wu, 4), "all_three": round(a3r, 4),
               "kl": round(kl_mean, 5), "answer_tokens": round(sum(len(o) for o in outs) / len(outs), 1),
               "ended": round(sum(o[-1] in (C.END, C.EOT) for o in outs) / len(outs), 4),
               "groups_all_same": int(((r == r[:, :1]).all(1)).sum().item()), "grad_norm": round(gn.item(), 4),
               "sample_s": round(t_sample, 2), "step_s": round(time.time() - ts, 2),
               "repeats": round(sum(C.repeated_trigrams(t) for t in texts) / len(texts), 3)}
        log["rows"].append(row)
        if (step + 1) % 10 == 0:
            print(name, row, flush=True)
            log["examples_at_" + str(step + 1)] = {"words": ex[0]["words"], "text": texts[0], "reward": rewards[0].item()}
        if step + 1 in save_at:
            policy.eval()
            C.save_weights(policy, ck(f"{name}-s{step + 1:03d}"), {"size": "robin", "run": name, "init": a.init, "step": step + 1})
            log["saved"].append(step + 1)
        if sha_at and step + 1 == sha_at:
            log["weights_sha256_at_" + str(sha_at)] = sha_state(policy)
    log["wall_s"] = round(time.time() - t0, 1)
    policy.eval()
    C.save_weights(policy, ck(name), {"size": "robin", "run": name, "init": a.init})
    log["weights_sha256"] = sha_state(policy)
    wj(f"grpo_{name}.json", log)
    print("done", name, log["wall_s"], "s", flush=True)
    del policy, refm, opt; torch.cuda.empty_cache()
    return log


def repro_check():
    w = json.load(open(os.path.join(C.RUNS, "robin-grpo.json")))
    me = json.load(open(os.path.join(OUT, "grpo_long.json")))   # the 400-step run: its first 200 steps are robin-grpo's
    keys = ("reward", "word_use", "kl", "answer_tokens", "ended", "groups_all_same", "grad_norm")
    same_rows = all(all(a[k] == b[k] for k in keys) for a, b in zip(w["rows"], me["rows"][:200])) and len(w["rows"]) == 200
    res = {"weights_equal_at_200": w["weights_sha256"] == me["weights_sha256_at_200"], "rows_equal_first_200": same_rows,
           "world_sha": w["weights_sha256"], "long_sha_at_200": me["weights_sha256_at_200"]}
    wj("repro_check.json", res)
    print("repro", res, flush=True)
    return res


def step_one():
    """The canonical run's first batch, regenerated exactly (robin-dpo, the same prompts and sampling call as step 1 of
    grpo.py): every group's 16 rewards, word use, lengths and texts, for the worked step of section 1."""
    C.set_deterministic()
    torch.manual_seed(0)
    policy = C.load("robin-dpo", "cuda")
    pool = load_pool()
    order = list(range(len(pool))); random.Random(0).shuffle(order)
    ex = [pool[order[j]] for j in range(16)]
    prompts_ = [C.prompt_ids(e["words"]) for e in ex for _ in range(16)]
    outs = C.sample(policy, prompts_, temperature=1.0, seed=0, batch=len(prompts_))
    groups = []
    for g, e in enumerate(ex):
        rows = []
        for k in range(16):
            o = outs[g * 16 + k]; t = C.story_of(o)
            rows.append({"text": t, "tokens": len(o), "ended": o[-1] in (C.END, C.EOT), "used": C.words_used(e["words"], t),
                         "all_three": C.word_score(e["words"], t)[1], "repeats": C.repeated_trigrams(t)})
        groups.append({"words": e["words"], "answers": rows})
    r = torch.tensor([[a["all_three"] for a in g["answers"]] for g in groups], dtype=torch.float)
    check = round(r.mean().item(), 4)
    wj("step_one.json", {"_about": step_one.__doc__.strip(), "reward_mean": check, "groups": groups})
    print("step one: reward", check, "(robin-grpo's log, step 1: 0.7109)", flush=True)


# ------------------------------------------------------------------------------------------------ RFT at matched answers
def rft(name="rft", init="robin-dpo", steps=200, prompts=16, group=16, batch=256, lr=1e-5, seed=0):
    """Rejection-sampling fine-tuning with GRPO's budget: robin-dpo answers exactly GRPO's 200 x 16 prompts with
    groups of 16 at temperature 1.0 (51,200 answers, sampled once, offline), keeps the answers that use all three
    words, and fine-tunes on them for one pass: answer-only loss, each answer's token losses averaged then the
    answers averaged (GRPO's form), batches of 256 answers, GRPO's optimiser (lr 1e-5 constant, AdamW (0.9, 0.95),
    no weight decay, clipping 1.0). The only differences from GRPO: the samples come from the start, not the current
    policy; failures are dropped instead of pushed down; no KL term."""
    C.set_deterministic()
    dev = "cuda"
    torch.manual_seed(seed)
    pool = load_pool()
    rng = random.Random(seed)
    order = list(range(len(pool))); rng.shuffle(order)
    sampler = C.load(init, dev)
    kept, n_all, t0 = [], 0, time.time()
    for step in range(steps):
        ex = [pool[order[(step * prompts + j) % len(pool)]] for j in range(prompts)]
        pr = [C.prompt_ids(e["words"]) for e in ex for _ in range(group)]
        outs = C.sample(sampler, pr, temperature=1.0, seed=seed * 100003 + step, batch=len(pr))
        for k, o in enumerate(outs):
            n_all += 1
            if C.word_score(ex[k // group]["words"], C.story_of(o))[1]:
                kept.append((pr[k], o))
    t_sample = time.time() - t0
    del sampler; torch.cuda.empty_cache()
    policy = C.load(init, dev).train()
    opt = torch.optim.AdamW(param_groups(policy, 0.0), lr=lr, betas=(0.9, 0.95), fused=True)
    random.Random(seed + 1).shuffle(kept)
    log = {"name": name, "init": init, "answers_sampled": n_all, "answers_kept": len(kept), "sample_s": round(t_sample, 1),
           "config": {"batch": batch, "lr": lr, "seed": seed}, "rows": []}
    nb = len(kept) // batch
    for b in range(nb):
        bb = kept[b * batch:(b + 1) * batch]
        seqs = [p + o for p, o in bb]; plen = [len(p) for p, _ in bb]
        lp, m = token_logp(policy, seqs, plen, dev)
        loss = (-(lp * m).sum(1) / m.sum(1).clamp(min=1)).mean()
        loss.backward()
        gn = torch.nn.utils.clip_grad_norm_(policy.parameters(), 1.0)
        opt.step(); opt.zero_grad(set_to_none=True)
        if (b + 1) % 10 == 0 or b + 1 == nb:
            log["rows"].append({"step": b + 1, "loss": round(loss.item(), 4), "grad_norm": round(gn.item(), 4)})
    log["steps"] = nb
    log["wall_s"] = round(time.time() - t0, 1)
    policy.eval()
    C.save_weights(policy, ck(name), {"size": "robin", "run": name, "init": init})
    log["weights_sha256"] = sha_state(policy)
    wj(f"rft_{name}.json", log)
    print("done", name, {k: log[k] for k in ("answers_sampled", "answers_kept", "steps", "wall_s")}, flush=True)
    del policy, opt; torch.cuda.empty_cache()


# ------------------------------------------------------------------------------------------------ more DPO, matched answers
def dpo2(name="dpo2", init="robin-dpo", rounds=2, beta=0.1, lr=1e-5, batch=32, warmup=10, seed=0):
    """Two more rounds of DPO from robin-dpo (also the frozen reference): in each round the current policy writes two
    answers (temperature 1.0) to every training-pool prompt (2 x 13,259 = 26,518 answers; 53,036 over two rounds,
    against GRPO's 51,200), the world's judge (dpo.judge: more required words wins, then fewer repeated 3-grams;
    ties dropped) decides each pair, and the policy trains one pass on the pairs with the world's DPO loss
    (beta 0.1, lr 1e-5, 10 warmup steps then cosine to 10% over both rounds, batch 32, AdamW (0.9, 0.95), no weight
    decay, clipping 1.0), lesson 10's online DPO run with robin-dpo as the start."""
    C.set_deterministic()
    dev = "cuda"
    torch.manual_seed(seed)
    pool = load_pool()
    policy = C.load(init, dev).train()
    refm = C.load(init, dev).eval()
    for p in refm.parameters():
        p.requires_grad_(False)
    opt = torch.optim.AdamW(param_groups(policy, 0.0), lr=lr, betas=(0.9, 0.95), fused=True)
    rng = random.Random(seed)
    log = {"name": name, "init": init, "config": {"rounds": rounds, "beta": beta, "lr": lr, "batch": batch}, "rounds": [], "rows": []}
    est_total = rounds * (len(pool) // batch)   # the schedule's length, fixed before the pairs are known
    step, t0, n_ans = 0, time.time(), 0
    for r in range(rounds):
        prompts = []
        for e in pool:
            prompts += [C.prompt_ids(e["words"])] * 2
        outs = C.sample(policy, prompts, temperature=1.0, seed=7000 + 97 * r)
        n_ans += len(outs)
        policy.train()
        pairs, why = [], {"words": 0, "repeats": 0, "tie": 0}
        for j, e in enumerate(pool):
            ia, ib = outs[2 * j], outs[2 * j + 1]
            v, w = D.judge(e["words"], C.story_of(ia), C.story_of(ib))
            why[w] += 1
            if v:
                pairs.append((C.prompt_ids(e["words"]), ia, ib) if v > 0 else (C.prompt_ids(e["words"]), ib, ia))
        rng.shuffle(pairs)
        log["rounds"].append({"round": r + 1, "answers": len(outs), "pairs": len(pairs), "decided_by": why})
        print(name, log["rounds"][-1], flush=True)
        for b in range(len(pairs) // batch):
            bb = pairs[b * batch:(b + 1) * batch]
            cur = lr_at(step, est_total, lr, warmup, "cosine")
            for g in opt.param_groups:
                g["lr"] = cur
            pr = [p for p, _, _ in bb]; ans = [c for _, c, _ in bb] + [x for _, _, x in bb]
            lp = D.seq_logp(policy, pr + pr, ans, dev)
            with torch.no_grad():
                lr_ref = D.seq_logp(refm, pr + pr, ans, dev)
            n = len(bb)
            z = beta * ((lp[:n] - lr_ref[:n]) - (lp[n:] - lr_ref[n:]))
            loss = -F.logsigmoid(z).mean()
            loss.backward()
            gn = torch.nn.utils.clip_grad_norm_(policy.parameters(), 1.0)
            opt.step(); opt.zero_grad(set_to_none=True); step += 1
            if step % 20 == 0:
                log["rows"].append({"step": step, "loss": round(loss.item(), 4), "acc": round((z > 0).float().mean().item(), 3),
                                    "grad_norm": round(gn.item(), 4), "lr": cur})
    log["steps"] = step; log["answers_sampled"] = n_ans
    log["wall_s"] = round(time.time() - t0, 1)
    policy.eval()
    C.save_weights(policy, ck(name), {"size": "robin", "run": name, "init": init})
    log["weights_sha256"] = sha_state(policy)
    wj(f"dpo2_{name}.json", log)
    print("done", name, log["steps"], "steps", n_ans, "answers", log["wall_s"], "s", flush=True)
    del policy, refm, opt; torch.cuda.empty_cache()


# ------------------------------------------------------------------------------------------------ evaluation
_PN = {}


def story_words_loss(m):
    """Lesson 8's story-words loss: its plain_normalised.py 'as is' set, other_tokens_loss (imported, not copied)."""
    if "seqs" not in _PN:
        sys.path.insert(0, L8)
        import plain_normalised as PN  # noqa: E402
        import pyarrow.parquet as pq
        val = [s.strip() for s in pq.read_table(os.path.join(C.DL, PN.VAL)).column("text").to_pylist() if s and s.strip()]
        tok = C.tokenizer()
        _PN["nl"] = torch.tensor(sorted(i for i in range(C.BASE_VOCAB) if "\n" in tok.decode([i]))).cuda()
        _PN["seqs"] = [([C.EOT] + e.ids)[:C.CTX + 1] for e in tok.encode_batch(val)]
        _PN["score"] = PN.score
    return _PN["score"](m, _PN["seqs"], _PN["nl"])["other_tokens_loss"]


def heldout_prompts():
    words = json.load(open(os.path.join(C.RUNS, "splits.json")))["heldout_words"]
    prompts, meta = [], []
    for p, w in enumerate(words):
        for k in range(4):
            prompts.append(C.prompt_ids(w)); meta.append((p, k))
    return words, prompts, meta


def sample_scores(m, words, prompts, meta):
    outs = []
    for b0 in range(0, len(prompts), 200):
        outs += C.sample(m, prompts[b0:b0 + 200], temperature=0.8, seeds=[1000 * p + k for p, k in meta[b0:b0 + 200]])
    texts = [C.story_of(o) for o in outs]
    n = len(outs)
    per_prompt = [0] * len(words)
    wu = a3 = ended = rep = men = 0
    for (p, k), ids, t in zip(meta, outs, texts):
        u, al = C.word_score(words[p], t)
        wu += u; a3 += al; per_prompt[p] += al; ended += int(ids[-1] in (C.END, C.EOT))
        rep += C.repeated_trigrams(t); men += mentions(words[p], t)
    res = {"word_use": round(wu / n, 4), "all_three": round(a3 / n, 4), "answer_tokens": round(sum(map(len, outs)) / n, 1),
           "ended": round(ended / n, 4), "repeats": round(rep / n, 3), "mentions": round(men / n, 3),
           "per_prompt_all_three": per_prompt}
    return res, texts


def batched_logp(model, prompts, answers, dev, bs=128):
    out = []
    for i in range(0, len(prompts), bs):
        with torch.no_grad():
            out.append(D.seq_logp(model, prompts[i:i + bs], answers[i:i + bs], dev).float())
    return torch.cat(out)


def evaluate(name, ref="robin-dpo"):
    C.set_deterministic()
    t0 = time.time()
    words, prompts, meta = heldout_prompts()
    m = C.load(ck(name))
    res = {"checkpoint": ck(name), "reference": ref}
    res["heldout_loss_raw"] = round(C.heldout_loss(m), 5)
    res["story_words_loss"] = story_words_loss(m)
    sc, texts = sample_scores(m, words, prompts, meta)
    res.update(sc)
    json.dump({"texts": texts}, open(os.path.join(BIG, f"answers_{name.replace('/', '_')}.json"), "w"))
    refm = C.load(ref)
    seeds = [4_000_000 + 10 * p + k for p, k in meta]
    outs1 = []
    for b0 in range(0, len(prompts), 200):
        outs1 += C.sample(m, prompts[b0:b0 + 200], temperature=1.0, seeds=seeds[b0:b0 + 200])
    d = batched_logp(m, prompts, outs1, "cuda") - batched_logp(refm, prompts, outs1, "cuda")
    ntok = sum(map(len, outs1))
    res["kl_t1"] = {"per_answer": round(d.mean().item(), 4), "per_token": round(d.sum().item() / ntok, 5),
                    "answer_tokens": round(ntok / len(outs1), 1)}
    if ref != "robin-sft":   # also from robin-sft, the start of preference tuning, for runs that began at robin-dpo
        sft = C.load("robin-sft")
        d2 = batched_logp(m, prompts, outs1, "cuda") - batched_logp(sft, prompts, outs1, "cuda")
        res["kl_t1_from_sft"] = {"per_answer": round(d2.mean().item(), 4), "per_token": round(d2.sum().item() / ntok, 5)}
        del sft
    res["wall_s"] = round(time.time() - t0, 1)
    wj(f"eval_{name.replace('/', '_')}.json", res)
    print("eval", name, {k: v for k, v in res.items() if k != "per_prompt_all_three"}, flush=True)
    del m, refm; torch.cuda.empty_cache()
    return res


def quick(names):
    C.set_deterministic()
    path = os.path.join(OUT, "quick.json")
    q = json.load(open(path)) if os.path.exists(path) else {}
    words, prompts, meta = heldout_prompts()
    for name in names:
        m = C.load(ck(name))
        sc, _ = sample_scores(m, words, prompts, meta)
        sc.pop("per_prompt_all_three")
        q[name] = sc
        print("quick", name, sc, flush=True)
        del m
        json.dump(q, open(path, "w"), indent=1)


# ------------------------------------------------------------------------------------------------ the queue
SAVE = (25, 50, 100, 150, 200)


def steps_names(name):
    return [f"{name}-s{s:03d}" for s in SAVE]


def all_runs(stage="robin"):
    if stage in ("robin", "1"):
        step_one()
        grpo("long", steps=400, save_at=(25, 50, 100, 150, 200, 250, 300, 350, 400), sha_at=200); repro_check()
        evaluate("long"); evaluate("long-s200"); quick([f"long-s{s:03d}" for s in (25, 50, 100, 150, 250, 300, 350)])
        for nm, kw in (("g4", dict(prompts=64, group=4)),):
            grpo(nm, **kw); evaluate(nm); quick(steps_names(nm))
        grpo("from_sft", init="robin-sft"); evaluate("from_sft", ref="robin-sft"); quick(steps_names("from_sft"))
        for nm, b in (("beta0.01", 0.01), ("beta0.16", 0.16)):
            grpo(nm, beta=b); evaluate(nm); quick(steps_names(nm))
    if stage in ("robin", "2"):
        rft("rft"); evaluate("rft")
        dpo2("dpo2"); evaluate("dpo2")
        grpo("seed1", seed=1); evaluate("seed1"); quick(steps_names("seed1"))
        grpo("frac", reward="frac"); evaluate("frac"); quick(steps_names("frac"))
        for nm in ("robin-sft", "robin-dpo", "robin-grpo"):
            evaluate(nm, ref="robin-sft" if nm == "robin-sft" else "robin-dpo")
    if stage == "3":   # fairness check for section 7: RFT at GRPO's rate barely moved robin-dpo; the same RFT at 10x the rate
        rft("rft_lr1e-4", lr=1e-4); evaluate("rft_lr1e-4")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "grpo":
        ap = argparse.ArgumentParser()
        ap.add_argument("name"); ap.add_argument("--init", default="robin-dpo"); ap.add_argument("--ref", default=None)
        ap.add_argument("--steps", type=int, default=200); ap.add_argument("--prompts", type=int, default=16)
        ap.add_argument("--group", type=int, default=16); ap.add_argument("--lr", type=float, default=1e-5)
        ap.add_argument("--beta", type=float, default=0.04); ap.add_argument("--seed", type=int, default=0)
        x = ap.parse_args(sys.argv[2:])
        grpo(x.name, init=x.init, ref=x.ref, steps=x.steps, prompts=x.prompts, group=x.group, lr=x.lr, beta=x.beta, seed=x.seed)
    elif cmd == "rft":
        rft(sys.argv[2])
    elif cmd == "dpo2":
        dpo2(sys.argv[2])
    elif cmd == "eval":
        evaluate(sys.argv[2], *(sys.argv[3:4]))
    elif cmd == "quick":
        quick(sys.argv[2:])
    elif cmd == "repro":
        repro_check()
    elif cmd == "step_one":
        step_one()
    elif cmd == "all":
        all_runs(*(sys.argv[2:3] or ["robin"]))
