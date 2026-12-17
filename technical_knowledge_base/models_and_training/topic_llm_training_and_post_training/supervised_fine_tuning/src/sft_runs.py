"""sft_runs.py: lesson 8's SFT runs on robin, each one change from the world's canonical robin-sft run.

  P=~/kb_data/llm_training/venv/bin/python
  $P sft_runs.py train <name> [options]   # one SFT run; checkpoint l8-<name> outside the repo, log out/<name>.json
  $P sft_runs.py eval <name> ...          # the world's evaluate.py on l8-<name> (or a world checkpoint), log out/eval_<name>.json
  $P sft_runs.py rft-sample               # robin-sft writes 2 answers per training prompt (temperature 1.0): the pool (POOL, outside the repo; its summary in out/rft_pool_summary.json)
  $P sft_runs.py all                      # the whole queue (run.sh runs it under the bench lock)

The training loop is the world's sft.py (src/world/sft.py) with its helpers imported, not copied: with no options it
reproduces robin-sft bit for bit (run 'repro' checks the weights' sha256 against the world's runs/robin-sft.json).
Options, each a change from the canonical run (2 epochs of the 13,259 training-pool examples, batch 32, lr 3e-4,
50 warmup steps then cosine to 10%, AdamW (0.9, 0.95), weight decay 0.1, clipping 1.0, answer-only loss, seed 0):
  --epochs E        passes over the data (the cosine schedule stretches to the new length)
  --lr X            peak learning rate
  --no-mask         grade every token, the prompt included (the world's sft.py --no-mask)
  --subset N        keep N examples of the pool (a fixed random choice); with --steps, repeat them to that many steps
  --steps S         total optimiser steps (overrides --epochs)
  --noisy F         replace the Words line of a fraction F of the examples by another example's words (wrong demonstrations)
  --replay K        add K windows of 256 plain pretraining-text tokens to every batch, graded on every token
  --reduce example  average the loss within each example, then over the batch (canonical: over all graded tokens)
  --init NAME       start from another checkpoint (default robin-base)
  --data rft        train on robin-sft's own answers that pass the word check (the pool (POOL, outside the repo; its summary in out/rft_pool_summary.json))
The world's files are not modified: logs go to this page's src/out/, checkpoints to the world's checkpoint folder
with the prefix l8-.
"""
import argparse, json, os, random, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.normpath(os.path.join(HERE, "../../src/world"))
sys.path.insert(0, WORLD)
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402
import numpy as np  # noqa: E402

import common as C  # noqa: E402
import sft as S  # noqa: E402
from pretrain import lr_at, param_groups, sha_state  # noqa: E402

POOL = os.path.join(os.environ.get("KB_DATA", os.path.expanduser("~/kb_data/llm_training")), "l8", "rft_pool.json")  # 4.8 MB, kept out of the repo
OUT = os.path.join(HERE, "out")
_world_write = C.write_json


def _write_here(path, obj):
    """Redirect the world scripts' run logs into this page's out/ (the world's runs/ stays untouched)."""
    _world_write(os.path.join(OUT, os.path.basename(path)), obj)


C.write_json = _write_here


def ckpt_name(name):
    return name if name.startswith("robin-") else "l8-" + name


def build_data(a, pool):
    rng = random.Random(1)
    if a.data == "rft":
        rf = json.load(open(POOL))
        pool = [{"i": r["i"], "words": r["words"], "story": r["text"]} for r in rf["kept"]]
    if a.data == "rft_human":   # the human demonstrations of the same prompts RFT kept: same prompts, human answers
        keep = {r["i"] for r in json.load(open(POOL))["kept"]}
        pool = [e for e in pool if e["i"] in keep]
    if a.subset:
        pool = rng.sample(pool, a.subset)
    noisy_ix = set()
    if a.noisy:
        noisy_ix = set(rng.sample(range(len(pool)), int(round(a.noisy * len(pool)))))
    data, prompt_tokens = [], 0
    others = [e["words"] for e in pool]
    for j, e in enumerate(pool):
        words = e["words"]
        if j in noisy_ix:       # another example's three words: a demonstration that does not match its request
            while True:
                w = others[rng.randrange(len(others))]
                if not any(C.words_used(w, e["story"])) and len(C.chat_example(w, e["story"])[0]) <= C.CTX + 1:
                    words = w; break
        ids, mask = C.chat_example(words, e["story"])
        prompt_tokens += mask.count(0)
        if a.no_mask:
            mask = [1] * (len(ids) - 1)
        data.append((ids, mask))
    return data, prompt_tokens


def loss_fn(model, x, y, m, reduce):
    with torch.autocast("cuda", dtype=torch.bfloat16):
        logits = model(x)[0]
    l = F.cross_entropy(logits.float().reshape(-1, C.VOCAB), y.reshape(-1), reduction="none").view_as(m)
    if reduce == "example":
        return ((l * m).sum(1) / m.sum(1).clamp(min=1)).mean()
    return (l * m).sum() / m.sum()


def train(a):
    C.set_deterministic()
    dev = "cuda"
    torch.manual_seed(a.seed)
    model = C.load(a.init, dev).train()
    pool = S.load_pool()
    data, prompt_tokens = build_data(a, pool)
    steps_per_epoch = len(data) // a.batch
    total = a.steps or steps_per_epoch * a.epochs
    opt = torch.optim.AdamW(param_groups(model, a.wd), lr=a.lr, betas=(0.9, 0.95), fused=True)
    cfg = vars(a) | {"examples": len(data), "steps": total, "answer_tokens": sum(sum(k) for _, k in data),
                     "prompt_tokens_in_data": prompt_tokens}
    log = {"name": a.name, "init": a.init, "config": cfg, "rows": []}
    rng = random.Random(a.seed)
    tr = C.load_bin("train") if a.replay else None
    rrng = np.random.default_rng(12345)
    chat_rows = lambda: model.wte.weight[[C.USER, C.ASSISTANT, C.END]].norm(dim=-1).tolist()
    log["chat_row_norms_before"] = [round(v, 4) for v in chat_rows()]
    t0, step, acc, nacc, ep = time.time(), 0, 0.0, 0, 0
    while step < total:
        order = list(range(len(data))); rng.shuffle(order)
        for b in range(steps_per_epoch):
            if step >= total:
                break
            lr = lr_at(step, total, a.lr, a.warmup, "cosine")
            for g in opt.param_groups:
                g["lr"] = lr
            bb = [data[i] for i in order[b * a.batch:(b + 1) * a.batch]]
            seqs, masks = [s for s, _ in bb], [k for _, k in bb]
            if a.replay:        # plain story windows from the pretraining text, every target graded
                for off in rrng.integers(0, len(tr) - C.CTX - 1, a.replay):
                    seqs.append(tr[off:off + C.CTX + 1].astype(np.int64).tolist()); masks.append([1] * C.CTX)
            x, y, m = S.pad_batch(seqs, masks, dev)
            loss = loss_fn(model, x, y, m, a.reduce)
            loss.backward()
            gn = torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step(); opt.zero_grad(set_to_none=True)
            acc += loss.item(); nacc += 1; step += 1
            if step % a.log_every == 0 or step == total:
                log["rows"].append({"step": step, "epoch": ep + 1, "lr": lr, "loss": round(acc / nacc, 5), "grad_norm": round(gn.item(), 4)})
                acc, nacc = 0.0, 0
        ep += 1
    log["epochs_run"] = ep
    log["chat_row_norms_after"] = [round(v, 4) for v in chat_rows()]
    log["wall_s"] = round(time.time() - t0, 1)
    model.eval()
    held = S.load_pool("heldout")
    with torch.no_grad():
        ex = [C.chat_example(e["words"], e["story"]) for e in held]
        x, y, m = S.pad_batch([s for s, _ in ex], [k for _, k in ex], dev)
        log["heldout_answer_loss"] = round(S.masked_loss(model, x, y, m).item(), 5)
    C.save_weights(model, ckpt_name(a.name), {"size": "robin", "run": a.name, "init": a.init})
    log["weights_sha256"] = sha_state(model)
    C.write_json(os.path.join(OUT, a.name + ".json"), log)
    print("done", a.name, log["rows"][-1], "held-out answer loss", log["heldout_answer_loss"], log["wall_s"], "s", flush=True)
    del model, opt
    torch.cuda.empty_cache()
    return log


def evaluate(names):
    import evaluate as E
    for n in names:
        ck = ckpt_name(n)
        E.main([ck])
        src = os.path.join(OUT, f"eval_{ck}.json")
        if ck != n and os.path.exists(src):
            os.replace(src, os.path.join(OUT, f"eval_{n}.json"))
        torch.cuda.empty_cache()


@torch.no_grad()
def rft_sample(per_prompt=2, temp=1.0):
    """robin-sft writes per_prompt answers to every training-pool prompt; the ones using all three words are kept.
    Each answer has its own seed (2,000,000 + 10 * pool position + sample number), so the pool is reproducible."""
    C.set_deterministic()
    m = C.load("robin-sft")
    pool = S.load_pool()
    prompts, meta = [], []
    for j, e in enumerate(pool):
        for k in range(per_prompt):
            prompts.append(C.prompt_ids(e["words"])); meta.append((j, k))
    t0, outs = time.time(), []
    for b0 in range(0, len(prompts), 2000):
        outs += C.sample(m, prompts[b0:b0 + 2000], temperature=temp,
                         seeds=[2_000_000 + 10 * j + k for j, k in meta[b0:b0 + 2000]])
        print("rft sampled", len(outs), round(time.time() - t0), "s", flush=True)
    kept, n3, ended = [], 0, 0
    seen = set()
    for (j, k), ids in zip(meta, outs):
        txt = C.story_of(ids)
        ok = ids[-1] in (C.END, C.EOT)
        u, al = C.word_score(pool[j]["words"], txt)
        n3 += al; ended += ok
        if al and ok and j not in seen and len(C.prompt_ids(pool[j]["words"])) + len(C.encode(txt)) + 1 <= C.CTX + 1:
            seen.add(j)                       # at most one kept answer per prompt
            kept.append({"i": pool[j]["i"], "words": pool[j]["words"], "text": txt})
    res = {"per_prompt": per_prompt, "temperature": temp, "answers": len(outs), "all_three": round(n3 / len(outs), 4),
           "ended": round(ended / len(outs), 4), "prompts_with_a_kept_answer": len(kept), "kept": kept,
           "wall_s": round(time.time() - t0, 1)}
    os.makedirs(os.path.dirname(POOL), exist_ok=True)
    _world_write(POOL, res)
    _world_write(os.path.join(OUT, "rft_pool_summary.json"), {k: res[k] for k in res if k != "kept"})
    print("rft pool", len(kept), "of", len(pool), "prompts; all three", res["all_three"], flush=True)


def parser():
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("--init", default="robin-base")
    ap.add_argument("--epochs", type=int, default=2)
    ap.add_argument("--batch", type=int, default=32)
    ap.add_argument("--lr", type=float, default=3e-4)
    ap.add_argument("--warmup", type=int, default=50)
    ap.add_argument("--wd", type=float, default=0.1)
    ap.add_argument("--no-mask", action="store_true")
    ap.add_argument("--subset", type=int, default=0)
    ap.add_argument("--steps", type=int, default=0)
    ap.add_argument("--noisy", type=float, default=0.0)
    ap.add_argument("--replay", type=int, default=0)
    ap.add_argument("--reduce", default="token", choices=["token", "example"])
    ap.add_argument("--data", default="instruct", choices=["instruct", "rft", "rft_human"])
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--log-every", type=int, default=20)
    return ap


QUEUE = [  # name, options: each one change from the canonical run
    ("repro", []),
    ("nomask", ["--no-mask"]),
    ("ep1", ["--epochs", "1"]), ("ep4", ["--epochs", "4"]), ("ep8", ["--epochs", "8"]), ("ep16", ["--epochs", "16"]),
    ("lr3e-5", ["--lr", "3e-5"]), ("lr1e-4", ["--lr", "1e-4"]), ("lr1e-3", ["--lr", "1e-3"]),
    ("n300", ["--subset", "300", "--steps", "828"]), ("n1000", ["--subset", "1000", "--steps", "828"]),
    ("n3000", ["--subset", "3000", "--steps", "828"]),
    ("noisy50", ["--noisy", "0.5"]), ("clean6630", ["--subset", "6630", "--steps", "828"]),
    ("replay8", ["--replay", "8"]),
    ("perexample", ["--reduce", "example"]),
]


QUEUE2 = [  # seeds: how much a result moves when only the data order changes (seed 1 and 2; the canonical run is seed 0)
    ("seed1", ["--seed", "1"]), ("seed2", ["--seed", "2"]),
    ("nomask_s1", ["--no-mask", "--seed", "1"]), ("nomask_s2", ["--no-mask", "--seed", "2"]),
]


def run_all():
    have = lambda n: os.path.exists(os.path.join(OUT, n + ".json")) and os.path.exists(os.path.join(OUT, f"eval_{n}.json"))
    for name, opts in QUEUE:
        if have(name):
            continue
        train(parser().parse_args([name] + opts))
        evaluate([name])
    if not os.path.exists(POOL):
        rft_sample()
    for name, opts in QUEUE2 + [("rft", ["--init", "robin-sft", "--data", "rft", "--lr", "1e-4"]),
                                # the control: the same extra training from robin-sft on 5,708 human demonstrations
                                ("rft_control", ["--init", "robin-sft", "--subset", "5708", "--lr", "1e-4"]),
                                # the fairer control (review round 1): RFT's own 5,708 prompts with their human stories
                                ("rft_sameprompts", ["--init", "robin-sft", "--data", "rft_human", "--lr", "1e-4"])]:
        if not have(name):
            train(parser().parse_args([name] + opts)); evaluate([name])


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "train":
        train(parser().parse_args(sys.argv[2:]))
    elif cmd == "eval":
        evaluate(sys.argv[2:])
    elif cmd == "rft-sample":
        rft_sample()
    elif cmd == "all":
        run_all()
