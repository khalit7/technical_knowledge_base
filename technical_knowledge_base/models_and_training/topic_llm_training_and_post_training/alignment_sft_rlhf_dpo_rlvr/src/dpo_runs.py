"""dpo_runs.py: lesson 10's preference-tuning runs on robin, each one change from the world's canonical robin-dpo run.

  P=~/kb_data/llm_training/venv/bin/python
  $P dpo_runs.py heldout-pairs           # judged pairs on the 200 held-out prompts (robin-sft, 4 answers each, T 1.0)
  $P dpo_runs.py train <name> [options]  # one preference run; checkpoint l10-<name> outside the repo, log out/train_<name>.json
  $P dpo_runs.py online <name> --rounds R  # iterative (online) DPO: R rounds, each samples fresh pairs from the current policy
  $P dpo_runs.py eval <name> ...         # the course's evaluation plus this lesson's extras, out/eval_<name>.json
  $P dpo_runs.py rm                      # a reward model: robin-sft with a scalar head, Bradley-Terry on the judged pairs
  $P dpo_runs.py all                     # the whole queue (run.sh runs it under the bench lock)

The training loop is the world's dpo.py (src/world/dpo.py) with its helpers imported, not copied: with no options it
reproduces robin-dpo bit for bit (run 'repro' checks the weights' sha256 against the world's runs/robin-dpo.json).
Canonical run: the 12,680 judged pairs of the world's pair file, one epoch, batch 32 (396 steps), beta 0.1,
lr 1e-5 with 10 warmup steps then cosine to 10%, AdamW (0.9, 0.95), no weight decay, clipping 1.0, seed 0,
reference = robin-sft frozen. Options, each a change:
  --beta B          the strength (DPO, no-reference, SimPO); for IPO, tau
  --loss L          dpo (default) | noref (DPO's loss on the raw log-probabilities, no reference) | ipo | simpo
  --gamma G         SimPO's target gap (default 1.0)
  --epochs E        passes over the pairs (the cosine schedule stretches)
  --seed S          the shuffle of the pairs (and torch's seed)
Logged every 10 steps: the loss, the accuracy (chosen's log-ratio above the rejected's), the margin, and, in nats
(not times beta), the batch means of log pi(y) - log pi_ref(y) for the chosen and the rejected answers. Every 33
steps (12 points over the canonical run) the same on the held-out pairs (never trained on).
The evaluation is the world's evaluate.py procedure (200 held-out prompts x 4 answers, temperature 0.8, seed
1000 x prompt + sample), reproduced here so the answers' token ids are kept, plus: the judged win rate against
robin-sft's answer with the same seed; repeated 3-grams per answer; the KL from robin-sft, estimated on 800 answers
sampled at temperature 1.0 (seed 4,000,000 + 10 x prompt + sample) as the mean over answers of
sum_t [log pi(y_t) - log pi_ref(y_t)]. The plain-story loss is not computed here: plain_story.py gives it (lesson 8's "as is"
other_tokens_loss, the only story-words figure the page uses). The world's files are not modified: logs go to this page's src/out/, checkpoints to the
world's checkpoint folder with the prefix l10-, sampled answers and pairs to <data>/l10/.
"""
import argparse, json, math, os, random, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.normpath(os.path.join(HERE, "../../src/world"))
sys.path.insert(0, WORLD)
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402

import common as C  # noqa: E402
import dpo as D  # noqa: E402
from sft import load_pool  # noqa: E402
from pretrain import lr_at, param_groups, sha_state  # noqa: E402

OUT = os.path.join(HERE, "out")
BIG = os.path.join(C.KB, "data", "l10")
os.makedirs(OUT, exist_ok=True); os.makedirs(BIG, exist_ok=True)


def wj(name, obj):
    with open(os.path.join(OUT, name), "w") as f:
        json.dump(obj, f, indent=1)


def ck(name):
    return name if name.startswith("robin-") else "l10-" + name


def heldout_words():
    return json.load(open(os.path.join(C.RUNS, "splits.json")))["heldout_words"]


# ------------------------------------------------------------------------------------------------ held-out pairs
@torch.no_grad()
def heldout_pairs():
    """robin-sft answers each held-out prompt 4 times at temperature 1.0 (seed 3,000,000 + 10 x prompt + sample);
    answers 0 and 1, and 2 and 3, form two candidate pairs, judged by the world's rule (ties dropped)."""
    C.set_deterministic()
    m = C.load("robin-sft")
    words = heldout_words()
    prompts, meta = [], []
    for p, w in enumerate(words):
        for k in range(4):
            prompts.append(C.prompt_ids(w)); meta.append((p, k))
    outs = C.sample(m, prompts, temperature=1.0, seeds=[3_000_000 + 10 * p + k for p, k in meta])
    pairs, why = [], {"words": 0, "repeats": 0, "tie": 0}
    for p, w in enumerate(words):
        for j in (0, 2):
            ia, ib = outs[4 * p + j], outs[4 * p + j + 1]
            v, r = D.judge(w, C.story_of(ia), C.story_of(ib))
            why[r] += 1
            if v == 0:
                continue
            cw, rj = (ia, ib) if v > 0 else (ib, ia)
            pairs.append({"p": p, "words": w, "chosen": cw, "rejected": rj, "reason": r})
    with open(os.path.join(BIG, "heldout_pairs.jsonl"), "w") as f:
        for q in pairs:
            f.write(json.dumps(q) + "\n")
    wj("heldout_pairs.json", {"prompts": len(words), "candidate_pairs": 2 * len(words), "pairs": len(pairs), "decided_by": why,
                              "chosen_all_three": round(sum(C.word_score(q["words"], C.story_of(q["chosen"]))[1] for q in pairs) / len(pairs), 4),
                              "rejected_all_three": round(sum(C.word_score(q["words"], C.story_of(q["rejected"]))[1] for q in pairs) / len(pairs), 4)})
    print("held-out pairs", len(pairs), why, flush=True)


def load_heldout_pairs():
    return [json.loads(l) for l in open(os.path.join(BIG, "heldout_pairs.jsonl"))]


@torch.no_grad()
def batched_logp(model, prompts, answers, dev, bs=128):
    out = []
    for i in range(0, len(prompts), bs):
        out.append(D.seq_logp(model, prompts[i:i + bs], answers[i:i + bs], dev).float())
    return torch.cat(out)


# ------------------------------------------------------------------------------------------------ losses
def pair_loss(a, lp, lr_ref, lens, n):
    """lp, lr_ref: summed log-probabilities of the 2n answers (chosen first); lens: answer lengths in tokens.
    Returns (loss, score of chosen, score of rejected), the scores being what the loss compares."""
    if a.loss == "dpo":
        sc, sr = a.beta * (lp[:n] - lr_ref[:n]), a.beta * (lp[n:] - lr_ref[n:])
        return -F.logsigmoid(sc - sr).mean(), sc, sr
    if a.loss == "noref":
        sc, sr = a.beta * lp[:n], a.beta * lp[n:]
        return -F.logsigmoid(sc - sr).mean(), sc, sr
    if a.loss == "ipo":     # Azar et al. 2023, Eq. 17, on summed log-ratios: (h - 1/(2 tau))^2, tau = a.beta
        sc, sr = lp[:n] - lr_ref[:n], lp[n:] - lr_ref[n:]
        return ((sc - sr - 1 / (2 * a.beta)) ** 2).mean(), sc, sr
    if a.loss == "simpo":   # Meng et al. 2024: length-averaged log-probability, no reference, target gap gamma
        sc, sr = a.beta * lp[:n] / lens[:n], a.beta * lp[n:] / lens[n:]
        return -F.logsigmoid(sc - sr - a.gamma).mean(), sc, sr
    raise ValueError(a.loss)


class HeldoutProbe:
    """The held-out pairs' log-probabilities under the reference (fixed) and, when called, under the policy."""
    def __init__(self, ref, dev):
        self.pairs = load_heldout_pairs()
        self.pr = [C.prompt_ids(q["words"]) for q in self.pairs]
        self.ans_w = [q["chosen"] for q in self.pairs]; self.ans_l = [q["rejected"] for q in self.pairs]
        self.dev = dev
        self.ref_w = batched_logp(ref, self.pr, self.ans_w, dev); self.ref_l = batched_logp(ref, self.pr, self.ans_l, dev)

    def __call__(self, policy, step):
        w = batched_logp(policy, self.pr, self.ans_w, self.dev); l = batched_logp(policy, self.pr, self.ans_l, self.dev)
        dw, dl = w - self.ref_w, l - self.ref_l
        return {"step": step, "chosen_change": round(dw.mean().item(), 4), "rejected_change": round(dl.mean().item(), 4),
                "chosen_logp": round(w.mean().item(), 3), "rejected_logp": round(l.mean().item(), 3),
                "acc": round((dw > dl).float().mean().item(), 4), "both_fell": round(((dw < 0) & (dl < 0)).float().mean().item(), 4),
                "gap_median": round((dw - dl).median().item(), 4)}


def make_args(**kw):
    a = argparse.Namespace(policy="robin-sft", beta=0.1, lr=1e-5, batch=32, epochs=1, warmup=10, seed=0, log_every=10,
                           loss="dpo", gamma=1.0, pairs=None, probe_every=33)
    for k, v in kw.items():
        setattr(a, k, v)
    return a


def train_steps(a, policy, ref, opt, pairs_iter, total, step0, log, probe, dev, accum):
    """Train on the pairs pairs_iter yields (lists of batch-size pairs); returns the step count reached."""
    step = step0
    for bb in pairs_iter:
        lr = lr_at(step, total, a.lr, a.warmup, "cosine")
        for g in opt.param_groups:
            g["lr"] = lr
        pr = [C.prompt_ids(p["words"]) for p in bb]
        ans = [p["chosen"] for p in bb] + [p["rejected"] for p in bb]
        lp = D.seq_logp(policy, pr + pr, ans, dev)
        with torch.no_grad():
            lr_ref = D.seq_logp(ref, pr + pr, ans, dev)
        n = len(bb)
        lens = torch.tensor([len(x) for x in ans], dtype=torch.float, device=dev)
        loss, sc, sr = pair_loss(a, lp, lr_ref, lens, n)
        loss.backward()
        gn = torch.nn.utils.clip_grad_norm_(policy.parameters(), 1.0)
        opt.step(); opt.zero_grad(set_to_none=True); step += 1
        with torch.no_grad():
            dw, dl = (lp[:n] - lr_ref[:n]).float(), (lp[n:] - lr_ref[n:]).float()
            accum["loss"] += loss.item(); accum["acc"] += (dw > dl).float().mean().item()
            accum["margin"] += (sc - sr).mean().item()
            accum["chosen_change"] += dw.mean().item(); accum["rejected_change"] += dl.mean().item()
            accum["chosen_logp"] += lp[:n].mean().item(); accum["rejected_logp"] += lp[n:].mean().item()
            accum["n"] += 1
        if step % a.log_every == 0 or step == total:
            k = accum.pop("n")
            log["rows"].append({"step": step, "lr": lr, "grad_norm": round(gn.item(), 4)} | {key: round(v / k, 5) for key, v in accum.items()})
            for key in list(accum):
                accum[key] = 0.0
            accum["n"] = 0
        if probe and (step % a.probe_every == 0 or step == total):
            log["heldout"].append(probe(policy, step))
    return step


def new_accum():
    return {"loss": 0.0, "acc": 0.0, "margin": 0.0, "chosen_change": 0.0, "rejected_change": 0.0,
            "chosen_logp": 0.0, "rejected_logp": 0.0, "n": 0}


def train(name, **kw):
    a = make_args(**kw)
    C.set_deterministic()
    dev = "cuda"
    torch.manual_seed(a.seed)
    pairs = [json.loads(l) for l in open(a.pairs or os.path.join(C.DATA, "dpo_pairs.jsonl"))]
    policy = C.load(a.policy, dev).train()
    ref = C.load(a.policy, dev).eval()
    for p in ref.parameters():
        p.requires_grad_(False)
    steps_per_epoch = len(pairs) // a.batch
    total = steps_per_epoch * a.epochs
    opt = torch.optim.AdamW(param_groups(policy, 0.0), lr=a.lr, betas=(0.9, 0.95), fused=True)
    log = {"name": name, "init": a.policy, "reference": a.policy, "config": vars(a) | {"n_pairs": len(pairs), "steps": total},
           "rows": [], "heldout": []}
    probe = HeldoutProbe(ref, dev)
    log["heldout"].append(probe(policy, 0))
    rng = random.Random(a.seed)
    t0, step, accum = time.time(), 0, new_accum()

    def it():
        for ep in range(a.epochs):
            order = list(range(len(pairs))); rng.shuffle(order)
            for b in range(steps_per_epoch):
                yield [pairs[i] for i in order[b * a.batch:(b + 1) * a.batch]]
    train_steps(a, policy, ref, opt, it(), total, 0, log, probe, dev, accum)
    log["wall_s"] = round(time.time() - t0, 1)
    policy.eval()
    C.save_weights(policy, ck(name), {"size": "robin", "run": name, "init": a.policy})
    log["weights_sha256"] = sha_state(policy)
    wj(f"train_{name}.json", log)
    print("done", name, log["rows"][-1], log["heldout"][-1], log["wall_s"], "s", flush=True)
    del policy, ref, opt; torch.cuda.empty_cache()
    return log


def online(name, rounds, seed=0, **kw):
    """Iterative DPO: the training pool is cut into `rounds` disjoint parts (a fixed shuffle); in round r the current
    policy writes two answers (temperature 1.0) to each prompt of part r, the world's judge decides each pair, and
    the policy trains one pass on them. Same total steps (396), batch, rate schedule, beta and reference (robin-sft)
    as the offline run; only where the pairs come from changes."""
    a = make_args(seed=seed, **kw)
    C.set_deterministic()
    dev = "cuda"
    torch.manual_seed(a.seed)
    pool = load_pool()
    order = list(range(len(pool))); random.Random(100 + seed).shuffle(order)
    parts = [[pool[i] for i in order[r::rounds]] for r in range(rounds)]
    total = 396
    per_round = [total // rounds + (1 if r < total % rounds else 0) for r in range(rounds)]
    policy = C.load(a.policy, dev).train()
    ref = C.load(a.policy, dev).eval()
    for p in ref.parameters():
        p.requires_grad_(False)
    opt = torch.optim.AdamW(param_groups(policy, 0.0), lr=a.lr, betas=(0.9, 0.95), fused=True)
    log = {"name": name, "init": a.policy, "reference": a.policy, "rounds": rounds, "config": vars(a) | {"steps": total},
           "rows": [], "heldout": [], "round_stats": []}
    probe = HeldoutProbe(ref, dev)
    log["heldout"].append(probe(policy, 0))
    rng = random.Random(a.seed)
    t0, step, accum = time.time(), 0, new_accum()
    for r in range(rounds):
        need = per_round[r] * a.batch
        got, extra = [], 0
        why = {"words": 0, "repeats": 0, "tie": 0}; c3 = r3 = 0
        while len(got) < need:
            prompts = []
            for e in parts[r]:
                prompts += [C.prompt_ids(e["words"])] * 2
            outs = C.sample(policy, prompts, temperature=1.0, seed=1000 * (seed + 1) + 97 * r + 13 * extra)
            policy.train()
            for j, e in enumerate(parts[r]):
                ia, ib = outs[2 * j], outs[2 * j + 1]
                v, why_r = D.judge(e["words"], C.story_of(ia), C.story_of(ib))
                why[why_r] += 1
                if v == 0:
                    continue
                cw, rj = (ia, ib) if v > 0 else (ib, ia)
                got.append({"i": e["i"], "words": e["words"], "chosen": cw, "rejected": rj, "reason": why_r})
                c3 += C.word_score(e["words"], C.story_of(cw))[1]; r3 += C.word_score(e["words"], C.story_of(rj))[1]
            extra += 1
        idx = list(range(len(got))); rng.shuffle(idx)
        use = [got[i] for i in idx[:need]]
        log["round_stats"].append({"round": r + 1, "prompts": len(parts[r]), "samplings": extra, "pairs": len(got), "used": len(use),
                                   "decided_by": why, "chosen_all_three": round(c3 / len(got), 4), "rejected_all_three": round(r3 / len(got), 4),
                                   "start_step": step})
        print("round", r + 1, log["round_stats"][-1], flush=True)
        step = train_steps(a, policy, ref, opt, (use[b * a.batch:(b + 1) * a.batch] for b in range(per_round[r])),
                           total, step, log, probe, dev, accum)
    log["wall_s"] = round(time.time() - t0, 1)
    policy.eval()
    C.save_weights(policy, ck(name), {"size": "robin", "run": name, "init": a.policy})
    log["weights_sha256"] = sha_state(policy)
    wj(f"train_{name}.json", log)
    print("done", name, log["rows"][-1], log["wall_s"], "s", flush=True)
    del policy, ref, opt; torch.cuda.empty_cache()


# ------------------------------------------------------------------------------------------------ evaluation
_SFT_CACHE = {}


def sft_answers():
    """robin-sft's evaluation answers (the same seeds), the opponent of every win rate."""
    if "a" not in _SFT_CACHE:
        p = os.path.join(BIG, "answers_robin-sft.json")
        _SFT_CACHE["a"] = json.load(open(p))["texts"]
    return _SFT_CACHE["a"]


@torch.no_grad()
def evaluate(name):
    C.set_deterministic()
    t0 = time.time()
    words = heldout_words()
    prompts, meta = [], []
    for p, w in enumerate(words):
        for k in range(4):
            prompts.append(C.prompt_ids(w)); meta.append((p, k))
    m = C.load(ck(name))
    ref = C.load("robin-sft")
    res = {"checkpoint": ck(name), "temperature": 0.8, "samples_per_prompt": 4, "n_prompts": len(words)}
    res["heldout_loss"] = round(C.heldout_loss(m), 5)
    outs = []
    for b0 in range(0, len(prompts), 200):
        outs += C.sample(m, prompts[b0:b0 + 200], temperature=0.8, seeds=[1000 * p + k for p, k in meta[b0:b0 + 200]])
    texts = [C.story_of(ids) for ids in outs]
    n = len(outs)
    wu = a3 = ended = rep = 0
    for (p, k), ids, t in zip(meta, outs, texts):
        u, al = C.word_score(words[p], t)
        wu += u; a3 += al; ended += int(ids[-1] in (C.END, C.EOT)); rep += C.repeated_trigrams(t)
    res.update(word_use=round(wu / n, 4), all_three=round(a3 / n, 4), answer_tokens=round(sum(map(len, outs)) / n, 1),
               ended=round(ended / n, 4), repeats=round(rep / n, 3))
    if name == "robin-sft":
        json.dump({"texts": texts}, open(os.path.join(BIG, "answers_robin-sft.json"), "w"))
    else:
        so = sft_answers()
        w = t_ = l = 0
        by = {"words": [0, 0], "repeats": [0, 0]}
        for (p, k), mine, theirs in zip(meta, texts, so):
            v, why = D.judge(words[p], mine, theirs)
            if v > 0:
                w += 1; by[why][0] += 1
            elif v < 0:
                l += 1; by[why][1] += 1
            else:
                t_ += 1
        res["vs_sft"] = {"wins": w, "ties": t_, "losses": l, "win_rate": round((w + t_ / 2) / n, 4),
                         "decided_by_words": by["words"], "decided_by_repeats": by["repeats"]}
    json.dump({"texts": texts}, open(os.path.join(BIG, f"answers_{name}.json"), "w"))
    # KL from robin-sft on the policy's own answers at temperature 1.0
    seeds = [4_000_000 + 10 * p + k for p, k in meta]
    outs1 = []
    for b0 in range(0, len(prompts), 200):
        outs1 += C.sample(m, prompts[b0:b0 + 200], temperature=1.0, seeds=seeds[b0:b0 + 200])
    lp = batched_logp(m, prompts, outs1, "cuda"); lr_ = batched_logp(ref, prompts, outs1, "cuda")
    d = (lp - lr_)
    ntok = sum(map(len, outs1))
    a3_1 = torch.tensor([C.word_score(words[p], C.story_of(o))[1] for (p, k), o in zip(meta, outs1)], dtype=torch.bool, device=d.device)
    res["kl_t1"] = {"per_answer": round(d.mean().item(), 4), "per_token": round(d.sum().item() / ntok, 5),
                    "answer_tokens": round(ntok / n, 1), "all_three": round(a3_1.float().mean().item(), 4),
                    "logratio_all_three": round(d[a3_1].mean().item(), 4) if a3_1.any() else None,
                    "logratio_not_all_three": round(d[~a3_1].mean().item(), 4) if (~a3_1).any() else None}
    res["wall_s"] = round(time.time() - t0, 1)
    wj(f"eval_{name}.json", res)
    print(name, {k: res[k] for k in ("heldout_loss", "word_use", "all_three", "answer_tokens", "ended", "repeats")},
          res.get("vs_sft"), res["kl_t1"], res["wall_s"], "s", flush=True)
    del m, ref; torch.cuda.empty_cache()


# ------------------------------------------------------------------------------------------------ reward model
class RM(torch.nn.Module):
    """robin-sft's body with its output layer replaced by one scalar head, read at the answer's last token."""
    def __init__(self, base):
        super().__init__()
        self.body = base
        self.head = torch.nn.Linear(base.cfg.d_model, 1)
        torch.nn.init.zeros_(self.head.weight); torch.nn.init.zeros_(self.head.bias)

    def forward(self, seqs, dev):
        seqs = [s[:C.CTX] for s in seqs]   # learned positions stop at 256: a re-encoded answer can be one token longer
        T = max(len(s) for s in seqs)
        x = torch.full((len(seqs), T), C.EOT, dtype=torch.long)
        last = torch.tensor([len(s) - 1 for s in seqs])
        for i, s in enumerate(seqs):
            x[i, :len(s)] = torch.tensor(s)
        x = x.to(dev)
        with torch.autocast("cuda", dtype=torch.bfloat16):
            h, pos = self.body.embed(x)
            for b in self.body.blocks:
                h, _, _ = b(h, pos, None, False)
            h = self.body.ln_f(h)
        h = h[torch.arange(len(seqs), device=dev), last.to(dev)].float()
        return self.head(h).squeeze(-1)


def rm(lr=3e-5, epochs=1, batch=32, seed=0):
    """Bradley-Terry: loss = -log sigmoid(r(chosen) - r(rejected)), on the world's 12,680 judged pairs, one pass."""
    C.set_deterministic()
    dev = "cuda"
    torch.manual_seed(seed)
    pairs = [json.loads(l) for l in open(os.path.join(C.DATA, "dpo_pairs.jsonl"))]
    model = RM(C.load("robin-sft", dev)).to(dev).train()
    steps_per_epoch = len(pairs) // batch
    total = steps_per_epoch * epochs
    opt = torch.optim.AdamW(param_groups(model, 0.0), lr=lr, betas=(0.9, 0.95), fused=True)
    rng = random.Random(seed)
    log = {"lr": lr, "epochs": epochs, "batch": batch, "pairs": len(pairs), "steps": total, "rows": []}
    step, acc_l, acc_a, k = 0, 0.0, 0.0, 0
    t0 = time.time()
    for ep in range(epochs):
        order = list(range(len(pairs))); rng.shuffle(order)
        for b in range(steps_per_epoch):
            for g in opt.param_groups:
                g["lr"] = lr_at(step, total, lr, 10, "cosine")
            bb = [pairs[i] for i in order[b * batch:(b + 1) * batch]]
            seqs = [C.prompt_ids(p["words"]) + p["chosen"] for p in bb] + [C.prompt_ids(p["words"]) + p["rejected"] for p in bb]
            r = model(seqs, dev)
            n = len(bb)
            loss = -F.logsigmoid(r[:n] - r[n:]).mean()
            loss.backward(); torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step(); opt.zero_grad(set_to_none=True); step += 1
            acc_l += loss.item(); acc_a += (r[:n] > r[n:]).float().mean().item(); k += 1
            if step % 33 == 0 or step == total:
                log["rows"].append({"step": step, "loss": round(acc_l / k, 4), "acc": round(acc_a / k, 4)}); acc_l = acc_a = 0.0; k = 0
    log["wall_s"] = round(time.time() - t0, 1)
    model.eval()
    hp = load_heldout_pairs()
    words = heldout_words()
    with torch.no_grad():
        sc = lambda seqs: torch.cat([model(seqs[i:i + 128], dev) for i in range(0, len(seqs), 128)])
        rw = sc([C.prompt_ids(q["words"]) + q["chosen"] for q in hp]); rl = sc([C.prompt_ids(q["words"]) + q["rejected"] for q in hp])
        right = (rw > rl).cpu().tolist()
        by = {}
        for q, ok in zip(hp, right):
            by.setdefault(q["reason"], [0, 0]); by[q["reason"]][0] += ok; by[q["reason"]][1] += 1
        log["heldout_pairs"] = {"n": len(hp), "acc": round(sum(right) / len(hp), 4),
                                "by_reason": {k: {"right": v[0], "n": v[1], "acc": round(v[0] / v[1], 4)} for k, v in by.items()}}
        # the same pairs scored by DPO's implicit reward, beta x (log pi_dpo - log pi_sft), for comparison
        pol, ref = C.load("robin-dpo"), C.load("robin-sft")
        pr = [C.prompt_ids(q["words"]) for q in hp]
        iw = batched_logp(pol, pr, [q["chosen"] for q in hp], dev) - batched_logp(ref, pr, [q["chosen"] for q in hp], dev)
        il = batched_logp(pol, pr, [q["rejected"] for q in hp], dev) - batched_logp(ref, pr, [q["rejected"] for q in hp], dev)
        ir = (iw > il).cpu().tolist()
        byi = {}
        for q, ok in zip(hp, ir):
            byi.setdefault(q["reason"], [0, 0]); byi[q["reason"]][0] += ok; byi[q["reason"]][1] += 1
        log["implicit_dpo_heldout_pairs"] = {"acc": round(sum(ir) / len(hp), 4),
                                             "by_reason": {k: {"right": v[0], "n": v[1], "acc": round(v[0] / v[1], 4)} for k, v in byi.items()}}
        # best of 4: among robin-sft's 4 evaluation answers to each held-out prompt, keep the one the reward model scores highest
        so = sft_answers()
        seqs = []
        for p, w in enumerate(words):
            for k in range(4):
                seqs.append(C.prompt_ids(w) + C.encode(so[4 * p + k]) + [C.END])
        s = sc(seqs).view(len(words), 4).cpu()
        a3 = torch.tensor([[C.word_score(w, so[4 * p + k])[1] for k in range(4)] for p, w in enumerate(words)], dtype=torch.float)
        pick = s.argmax(1)
        log["best_of_4"] = {"random_pick_all_three": round(a3.mean().item(), 4),
                            "rm_pick_all_three": round(a3[torch.arange(len(words)), pick].mean().item(), 4),
                            "oracle_all_three": round(a3.max(1).values.mean().item(), 4),
                            "score_all_three_mean": round(s[a3 == 1].mean().item(), 3), "score_other_mean": round(s[a3 == 0].mean().item(), 3)}
        # the worked example: the scores of the 4 answers to the first held-out prompt
        log["example"] = {"words": words[0], "scores": [round(v, 3) for v in s[0].tolist()],
                          "all_three": a3[0].tolist(), "texts": [so[k][:400] for k in range(4)]}
    C.save_weights(model.body, "l10-rm-body", {"size": "robin", "run": "rm"})
    torch.save(model.head.state_dict(), os.path.join(C.CKPT, "l10-rm-head.pt"))
    wj("rm.json", log)
    print("rm", log["rows"][-1], log["heldout_pairs"], log["implicit_dpo_heldout_pairs"], log["best_of_4"], flush=True)
    del model, pol, ref, opt; torch.cuda.empty_cache()


# ------------------------------------------------------------------------------------------------ the queue
RUNS = [  # name, options
    ("repro", {}),
    ("seed1", {"seed": 1}), ("seed2", {"seed": 2}),
    ("beta0.01", {"beta": 0.01}), ("beta0.03", {"beta": 0.03}), ("beta0.3", {"beta": 0.3}), ("beta1", {"beta": 1.0}),
    ("noref", {"loss": "noref"}),
    ("ep4", {"epochs": 4}),
    ("ipo", {"loss": "ipo", "beta": 0.1}),
    ("simpo", {"loss": "simpo", "beta": 2.0, "gamma": 1.0}),
]


def all_runs():
    t0 = time.time()
    if not os.path.exists(os.path.join(BIG, "heldout_pairs.jsonl")):
        heldout_pairs()
    have = lambda f: os.path.exists(os.path.join(OUT, f))
    for n in ("robin-sft", "robin-dpo"):
        if not have(f"eval_{n}.json"):
            evaluate(n)
    for name, kw in RUNS:
        if have(f"train_{name}.json") and (name == "repro" or have(f"eval_{name}.json")):
            continue
        log = train(name, **kw)
        if name == "repro":
            want = json.load(open(os.path.join(C.RUNS, "robin-dpo.json")))["weights_sha256"]
            print("repro matches robin-dpo:", log["weights_sha256"] == want, flush=True)
            wj("repro_check.json", {"matches_world_robin_dpo": log["weights_sha256"] == want, "sha256": log["weights_sha256"]})
        else:
            evaluate(name)
    for r in (3, 6):
        if not have(f"eval_online{r}.json"):
            online(f"online{r}", r); evaluate(f"online{r}")
    if not have("rm.json"):
        rm()
    print("all done", round(time.time() - t0), "s", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["heldout-pairs", "train", "online", "eval", "rm", "all"])
    ap.add_argument("names", nargs="*")
    ap.add_argument("--beta", type=float); ap.add_argument("--loss"); ap.add_argument("--gamma", type=float)
    ap.add_argument("--epochs", type=int); ap.add_argument("--seed", type=int); ap.add_argument("--lr", type=float)
    ap.add_argument("--rounds", type=int, default=3)
    a = ap.parse_args()
    kw = {k: v for k, v in vars(a).items() if k in ("beta", "loss", "gamma", "epochs", "seed", "lr") and v is not None}
    if a.cmd == "heldout-pairs":
        heldout_pairs()
    elif a.cmd == "train":
        train(a.names[0], **kw)
    elif a.cmd == "online":
        online(a.names[0], a.rounds, **kw)
    elif a.cmd == "eval":
        for n in a.names:
            evaluate(n)
    elif a.cmd == "rm":
        rm()
    else:
        all_runs()
