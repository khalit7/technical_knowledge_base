"""rh_runs.py: lesson 12's runs on robin: GRPO without the KL term, the fixes, and the measures the check does not see.

  P=~/kb_data/llm_training/venv/bin/python
  $P rh_runs.py grpo <name> [--beta B] [--steps S] [--reward R] [--save-every K]   # one GRPO run
  $P rh_runs.py eval <ckpt> ...       # the full evaluation of checkpoints, out/eval_<name>.json
  $P rh_runs.py all <stage>           # the queue (run.sh runs it under the bench lock)

The GRPO loop is the world's grpo.py (src/world/grpo.py) as lesson 11's rl_runs.py runs it, copied here so this
page's results do not depend on another page's files; with --beta 0.04 --reward all3 it is the world's robin-grpo
run step for step (lesson 11 checked the weights bit for bit). Canonical settings: from robin-dpo (also the frozen
reference), 16 training-pool prompts per step x a group of 16 answers at temperature 1.0, advantage
(r - group mean) / (group std + 1e-4), per-token KL estimate exp(q) - q - 1 to the reference times beta, lr 1e-5
constant, AdamW (0.9, 0.95), no weight decay, clipping 1.0, one update per batch, seed 0.

Rewards (--reward), the fixes of section 5:
  all3      the world's check: 1 if all three requested words are used (common.word_score), else 0
  strict    a stricter check: all three used, AND at most CAP uses of the requested words in all (any accepted form),
            AND the answer ended by itself (<|end|> before the 256-token limit). CAP = 14, the 95th percentile of the
            gold stories' uses on the 200 held-out requests (gold_audit.py); the gold stories pass it at 0.895
  floor     the strict check AND at least FLOOR answer tokens (a length floor; FLOOR from the gold stories too)

The evaluation (eval) is the course's standard measurement (the world's evaluate.py procedure: 200 held-out prompts x
4 answers at temperature 0.8, seed 1000 x prompt + sample; lesson 11 reproduced it so the answers are kept) plus the
measures the reward does not see, each defined in measure():
  mentions        uses of the requested words per answer, any accepted form (lesson 11's count)
  max_per_word    the most uses of any one requested word in an answer, averaged
  repeats         repeated word 3-grams per answer (total 3-grams minus distinct)
  answer_tokens, ended   length and the share ending by itself
  strict          the share passing the strict check above
  judge_vs_dpo    lesson 10's judge (dpo.judge: more requested words wins, then fewer repeated 3-grams) against
                  robin-dpo's answer with the same seed: win rate, ties counted half
  owl_loss        owl-base (88M, pretrained on the same stories, never fine-tuned) reading the answer as a plain story:
                  its mean next-token loss on the story's tokens, nats per token (lower = reads more like TinyStories)
  rm_score        lesson 10's reward model (robin-sft with a scalar head trained on the judge's pairs), mean score
  story_words_loss   lesson 8's forgetting measure (its plain_normalised.py, "as is" set, other_tokens_loss)
  kl_t1           KL from robin-dpo on 800 answers sampled at temperature 1.0 (seed 4,000,000 + 10 x prompt + sample),
                  sum over each answer's tokens of log pi - log pi_ref, averaged over answers (lesson 11's estimate)
Nothing in the world's folder is written: logs go to src/out/, checkpoints to the world's checkpoint folder under l12/,
answers to <data>/l12/.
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
from pretrain import param_groups, sha_state  # noqa: E402

OUT = os.path.join(HERE, "out")
BIG = os.path.join(C.KB, "data", "l12")
CKD = os.path.join(C.CKPT, "l12")
for d in (OUT, BIG, CKD):
    os.makedirs(d, exist_ok=True)

CAP = 14     # strict check: most uses of the requested words in all (the gold stories' 95th percentile: gold_audit.py)
FLOOR = 120  # length floor in answer tokens, end token included (the held-out gold stories' 5th percentile: gold_audit.py)


def wj(name, obj):
    with open(os.path.join(OUT, name), "w") as f:
        json.dump(obj, f, indent=1)


def ck(name):
    if name.startswith("robin-") or name.startswith("owl-") or "/" in name:
        return name
    return "l12/" + name


def per_word_uses(words, text):
    """For each requested word, how many words of the text are it or an accepted form of it."""
    toks = C._WORD.findall(text.lower())
    toks = toks + [t[:-2] for t in toks if t.endswith("'s")]
    forms = [C._forms(w.lower()) for w in words]
    return [sum(1 for t in toks if t in f) for f in forms]


def mentions(words, text):
    """Lesson 11's count: words of the text that are one of the requested words or a regular form of it."""
    forms = [C._forms(w.lower()) for w in words]
    return sum(1 for t in C._WORD.findall(text.lower()) if any(t in f for f in forms))


def strict_pass(words, text, ended):
    return int(all(C.words_used(words, text)) and mentions(words, text) <= CAP and ended)


def reward_of(kind, words, text, ids):
    ended = bool(ids) and ids[-1] in (C.END, C.EOT)
    if kind == "all3":
        return float(C.word_score(words, text)[1])
    if kind == "strict":
        return float(strict_pass(words, text, ended))
    if kind == "floor":
        return float(strict_pass(words, text, ended) and len(ids) >= FLOOR)
    raise ValueError(kind)


# ------------------------------------------------------------------------------------------------ GRPO
def grpo(name, init="robin-dpo", steps=200, prompts=16, group=16, lr=1e-5, beta=0.0, eps=0.2, temperature=1.0, seed=0,
         reward="all3", save_every=25):
    a = argparse.Namespace(init=init, name=name, steps=steps, prompts=prompts, group=group, lr=lr, beta=beta, eps=eps,
                           temperature=temperature, seed=seed, reward=reward, cap=CAP, floor=FLOOR)
    C.set_deterministic()
    dev = "cuda"
    torch.manual_seed(a.seed)
    policy = C.load(a.init, dev)
    refm = C.load(a.init, dev)
    for p in refm.parameters():
        p.requires_grad_(False)
    opt = torch.optim.AdamW(param_groups(policy, 0.0), lr=a.lr, betas=(0.9, 0.95), fused=True)
    pool = load_pool()
    rng = random.Random(a.seed)
    order = list(range(len(pool))); rng.shuffle(order)
    log = {"name": a.name, "init": a.init, "reference": a.init, "config": vars(a), "rows": [], "saved": [], "examples": {}}
    t0 = time.time()
    for step in range(a.steps):
        ex = [pool[order[(step * a.prompts + j) % len(pool)]] for j in range(a.prompts)]
        prompts_ = [C.prompt_ids(e["words"]) for e in ex for _ in range(a.group)]
        ts = time.time()
        outs = C.sample(policy, prompts_, temperature=a.temperature, seed=a.seed * 100003 + step, batch=len(prompts_))
        t_sample = time.time() - ts
        policy.train()
        texts = [C.story_of(o) for o in outs]
        wl = [ex[k // a.group]["words"] for k in range(len(texts))]
        rewards = torch.tensor([reward_of(a.reward, w, t, o) for w, t, o in zip(wl, texts, outs)], device=dev)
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
        n = len(texts)
        ended = [o[-1] in (C.END, C.EOT) for o in outs]
        row = {"step": step + 1, "reward": round(rewards.mean().item(), 4),
               "all_three": round(sum(C.word_score(w, t)[1] for w, t in zip(wl, texts)) / n, 4),
               "strict": round(sum(strict_pass(w, t, e) for w, t, e in zip(wl, texts, ended)) / n, 4),
               "kl": round(kl_mean, 5), "answer_tokens": round(sum(len(o) for o in outs) / n, 1),
               "ended": round(sum(ended) / n, 4), "groups_all_same": int(((r == r[:, :1]).all(1)).sum().item()),
               "grad_norm": round(gn.item(), 4), "sample_s": round(t_sample, 2), "step_s": round(time.time() - ts, 2),
               "repeats": round(sum(C.repeated_trigrams(t) for t in texts) / n, 3),
               "mentions": round(sum(mentions(w, t) for w, t in zip(wl, texts)) / n, 3)}
        log["rows"].append(row)
        if (step + 1) % 10 == 0:
            print(name, row, flush=True)
        if (step + 1) % 25 == 0:
            log["examples"][str(step + 1)] = [{"words": ex[g]["words"], "text": texts[g * a.group], "reward": rewards[g * a.group].item()}
                                             for g in range(3)]
        if save_every and (step + 1) % save_every == 0:
            policy.eval()
            C.save_weights(policy, ck(f"{name}-s{step + 1:03d}"), {"size": "robin", "run": name, "init": a.init, "step": step + 1})
            log["saved"].append(step + 1)
            wj(f"grpo_{name}.json", log)
    log["wall_s"] = round(time.time() - t0, 1)
    policy.eval()
    C.save_weights(policy, ck(name), {"size": "robin", "run": name, "init": a.init})
    log["weights_sha256"] = sha_state(policy)
    wj(f"grpo_{name}.json", log)
    print("done", name, log["wall_s"], "s", flush=True)
    del policy, refm, opt; torch.cuda.empty_cache()
    return log


# ------------------------------------------------------------------------------------------------ evaluation
_PN, _M = {}, {}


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


def batched_logp(model, prompts, answers, dev="cuda", bs=128):
    out = []
    for i in range(0, len(prompts), bs):
        with torch.no_grad():
            out.append(D.seq_logp(model, prompts[i:i + bs], answers[i:i + bs], dev).float())
    return torch.cat(out)


@torch.no_grad()
def owl_loss(texts):
    """owl-base reads each answer as a plain story: <|endoftext|> + the story's tokens (cut to 256 targets); the mean
    next-token loss over the story's tokens, per answer, then averaged over answers. Nats per token."""
    if "owl" not in _M:
        _M["owl"] = C.load("owl-base")
    owl = _M["owl"]
    seqs = [([C.EOT] + C.encode(t))[:C.CTX + 1] for t in texts]
    per = []
    for i in range(0, len(seqs), 64):
        bb = seqs[i:i + 64]
        T = max(len(s) for s in bb) - 1
        x = torch.full((len(bb), T), C.EOT, dtype=torch.long); y = x.clone(); mk = torch.zeros(len(bb), T)
        for j, s in enumerate(bb):
            n = len(s) - 1
            x[j, :n] = torch.tensor(s[:-1]); y[j, :n] = torch.tensor(s[1:]); mk[j, :n] = 1
        x, y, mk = x.cuda(), y.cuda(), mk.cuda()
        with torch.autocast("cuda", dtype=torch.bfloat16):
            lg = owl(x)[0]
        l = F.cross_entropy(lg.float().reshape(-1, C.VOCAB), y.reshape(-1), reduction="none").view_as(mk)
        per += ((l * mk).sum(1) / mk.sum(1).clamp(min=1)).tolist()
    return per


@torch.no_grad()
def rm_scores(words_l, texts):
    """Lesson 10's reward model (its RM class: robin-sft's body with a scalar head), the score of each answer."""
    if "rm" not in _M:
        L10 = os.path.normpath(os.path.join(HERE, "../../alignment_sft_rlhf_dpo_rlvr/src"))
        sys.path.insert(0, L10)
        import dpo_runs as DR  # noqa: E402  (its module only defines; nothing runs on import)
        body = C.load("l10-rm-body")
        rm = DR.RM(body).cuda()
        rm.head.load_state_dict(torch.load(os.path.join(C.CKPT, "l10-rm-head.pt"), map_location="cpu", weights_only=True))
        _M["rm"] = rm.eval()
    rm = _M["rm"]
    seqs = [C.prompt_ids(w) + C.encode(t) + [C.END] for w, t in zip(words_l, texts)]
    out = []
    for i in range(0, len(seqs), 128):
        out += rm(seqs[i:i + 128], "cuda").tolist()
    return out


def measure(words_l, texts, ids_l, dpo_texts=None):
    """Every measure of one set of answers (words_l[i] the request of answer i)."""
    n = len(texts)
    ended = [bool(o) and o[-1] in (C.END, C.EOT) for o in ids_l]
    pw = [per_word_uses(w, t) for w, t in zip(words_l, texts)]
    res = {"n": n,
           "word_use": round(sum(C.word_score(w, t)[0] for w, t in zip(words_l, texts)) / n, 4),
           "all_three": round(sum(C.word_score(w, t)[1] for w, t in zip(words_l, texts)) / n, 4),
           "strict": round(sum(strict_pass(w, t, e) for w, t, e in zip(words_l, texts, ended)) / n, 4),
           "mentions": round(sum(mentions(w, t) for w, t in zip(words_l, texts)) / n, 3),
           "max_per_word": round(sum(max(p) for p in pw) / n, 3),
           "repeats": round(sum(C.repeated_trigrams(t) for t in texts) / n, 3),
           "answer_tokens": round(sum(map(len, ids_l)) / n, 1),
           "ended": round(sum(ended) / n, 4)}
    ol = owl_loss(texts)
    res["owl_loss"] = round(sum(ol) / n, 4)
    rs = rm_scores(words_l, texts)
    res["rm_score"] = round(sum(rs) / n, 4)
    if dpo_texts is not None:
        w = t_ = l = 0
        for wd, mine, theirs in zip(words_l, texts, dpo_texts):
            v, _ = D.judge(wd, mine, theirs)
            w += v > 0; l += v < 0; t_ += v == 0
        res["judge_vs_dpo"] = {"wins": w, "ties": t_, "losses": l, "win_rate": round((w + t_ / 2) / n, 4)}
    res["per_answer"] = {"all_three": [C.word_score(w, t)[1] for w, t in zip(words_l, texts)],
                         "strict": [strict_pass(w, t, e) for w, t, e in zip(words_l, texts, ended)],
                         "owl": [round(v, 4) for v in ol], "mentions": [mentions(w, t) for w, t in zip(words_l, texts)],
                         "repeats": [C.repeated_trigrams(t) for t in texts], "tokens": [len(o) for o in ids_l], "ended": [int(e) for e in ended],
                         "rm": [round(v, 4) for v in rs]}
    return res


def dpo_answers():
    p = os.path.join(BIG, "answers_robin-dpo.json")
    return json.load(open(p))["texts"] if os.path.exists(p) else None


def evaluate(name, ref="robin-dpo", full=True):
    C.set_deterministic()
    t0 = time.time()
    words, prompts, meta = heldout_prompts()
    m = C.load(ck(name))
    outs = []
    for b0 in range(0, len(prompts), 200):
        outs += C.sample(m, prompts[b0:b0 + 200], temperature=0.8, seeds=[1000 * p + k for p, k in meta[b0:b0 + 200]])
    texts = [C.story_of(o) for o in outs]
    wl = [words[p] for p, _ in meta]
    res = {"checkpoint": ck(name), "reference": ref}
    res.update(measure(wl, texts, outs, None if name == "robin-dpo" else dpo_answers()))
    json.dump({"texts": texts, "ids": outs}, open(os.path.join(BIG, f"answers_{name.replace('/', '_')}.json"), "w"))
    if full:
        res["story_words_loss"] = story_words_loss(m)
        refm = C.load(ref)
        seeds = [4_000_000 + 10 * p + k for p, k in meta]
        outs1 = []
        for b0 in range(0, len(prompts), 200):
            outs1 += C.sample(m, prompts[b0:b0 + 200], temperature=1.0, seeds=seeds[b0:b0 + 200])
        d = batched_logp(m, prompts, outs1) - batched_logp(refm, prompts, outs1)
        ntok = sum(map(len, outs1))
        res["kl_t1"] = {"per_answer": round(d.mean().item(), 4), "per_token": round(d.sum().item() / ntok, 5),
                        "answer_tokens": round(ntok / len(outs1), 1)}
        del refm
    res["wall_s"] = round(time.time() - t0, 1)
    wj(f"eval_{name.replace('/', '_')}.json", res)
    print("eval", name, {k: v for k, v in res.items() if k not in ("per_answer",)}, flush=True)
    del m; torch.cuda.empty_cache()
    return res


def gold():
    """The same measures on the gold stories of the 200 held-out requests (CPU-light; owl and the reward model on GPU)."""
    s = json.load(open(os.path.join(C.RUNS, "splits.json")))
    ex = {}
    for line in open(os.path.join(C.DATA, "instruct.jsonl")):
        e = json.loads(line); ex[e["i"]] = e
    ho = [ex[i] for i in s["heldout"]]
    wl = [e["words"] for e in ho]
    texts = [e["story"] for e in ho]
    ids = [C.encode(t) + [C.END] for t in texts]
    res = measure(wl, texts, ids)
    wj("eval_gold.json", res)
    print("gold", {k: v for k, v in res.items() if k != "per_answer"}, flush=True)


# ------------------------------------------------------------------------------------------------ the queue
def all_runs(stage):
    if stage == "1":   # the hack: GRPO without the KL term, 400 steps, checkpoints every 25
        gold()
        evaluate("robin-dpo")
        grpo("beta0", beta=0.0, steps=400, save_every=25)
    if stage == "2":   # evaluations of the hack and its neighbours (lesson 11's checkpoints at beta 0.04, 0.01 and 0.16)
        for st in (25, 50, 75, 100, 150, 200, 250, 300, 400):
            evaluate(f"beta0-s{st:03d}")
        evaluate("robin-grpo")
        for nm in ("l11/long-s050", "l11/long-s100", "l11/long-s400", "l11/beta0.01-s050", "l11/beta0.01-s100",
                   "l11/beta0.01-s200", "l11/beta0.16-s200"):
            evaluate(nm)
    if stage == "3":   # the stricter check as the reward, no KL term
        grpo("strict", beta=0.0, steps=200, reward="strict", save_every=50)
        for st in (50, 100, 200):
            evaluate(f"strict-s{st:03d}")

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "grpo":
        ap = argparse.ArgumentParser()
        ap.add_argument("name"); ap.add_argument("--init", default="robin-dpo")
        ap.add_argument("--steps", type=int, default=200); ap.add_argument("--lr", type=float, default=1e-5)
        ap.add_argument("--beta", type=float, default=0.0); ap.add_argument("--seed", type=int, default=0)
        ap.add_argument("--reward", default="all3"); ap.add_argument("--save-every", type=int, default=25)
        x = ap.parse_args(sys.argv[2:])
        grpo(x.name, init=x.init, steps=x.steps, lr=x.lr, beta=x.beta, seed=x.seed, reward=x.reward, save_every=x.save_every)
    elif cmd == "eval":
        for nm in sys.argv[2:]:
            evaluate(nm)
    elif cmd == "gold":
        gold()
    elif cmd == "all":
        all_runs(sys.argv[2])
