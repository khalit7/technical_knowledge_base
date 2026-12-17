"""anneal.py: what the end of a pretraining run buys, split into the rate part and the data part (lesson 7).

One trunk, then five branches from the same saved state, each the same number of steps on the same TinyStories windows:
  stable   learning rate held at its peak, same data         (the reference: no anneal)
  decay    learning rate falls linearly to zero, same data    (the rate part alone)
  data     learning rate held, a share q of each batch replaced by Words-task examples as plain text   (the data part alone)
  both     learning rate to zero and the Words-task examples  (an anneal as OLMo 2 or Llama 3 run it)
  contam   as both, but the Words-task pool also holds the 200 held-out examples the evaluation uses (contamination)
The Words-task examples are the TinyStories-Instruct training pool of the world (runs/splits.json "train"), minus 200
probe prompts kept out of every branch, written as plain text: <|endoftext|>Words: dog, ball, happy\nStory: Once ...
(no chat tokens: a base model's data). The trunk is warmup then a constant learning rate (the stable stretch of WSD).

Measured at the end of the trunk, at the end of every branch and at trunk checkpoints (eval_model):
  heldout_loss  next-token loss on all of TinyStories validation (nats per token); at trunk checkpoints only on its first
                512 windows (a quick estimate that reads lower) unless --full-evals is given
  cloze         a 4-choice ending test scored by likelihood (cloze.py): accuracy by summed and by per-token log-prob
  words         the Words task in the plain format: prompt "<|endoftext|>Words: a, b, c\nStory:", 4 samples per prompt at
                temperature 0.8, each seeded by its index; word use and all-three on the 200 held-out prompts and on the
                200 probe prompts
Writes runs/anneal_<tag>.json. Run from src/ under the bench lock:
  sh ../../src/world/gpu.sh l7 $P anneal.py --size robin --tag robin --trunk-steps 20000 --branch-steps 4000 --q 0.15 --evals 1000,3000,8000,14000
The trunk again with every checkpoint on the full split and no branches (section 6's Figure 6):
  ... anneal.py --size robin --tag robintrunk --trunk-steps 20000 --q 0.15 --evals 1000,3000,8000,14000 --full-evals --branches ""
The wren pilot: --size wren --tag wrenpilot (defaults: 4000 trunk steps, 1000 branch steps, q 0.25, evals 500,1000,2000).
"""
import argparse, copy, json, math, os, random, sys, time

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../src/world"))
import common as C  # noqa: E402
import cloze  # noqa: E402

PROBE_SEED = 7          # which 200 training-pool prompts are kept out of every branch (the clean probe set)


def param_groups(model, wd):
    dec = [p for p in model.parameters() if p.dim() >= 2]
    nod = [p for p in model.parameters() if p.dim() < 2]
    return [{"params": dec, "weight_decay": wd}, {"params": nod, "weight_decay": 0.0}]


def words_sets():
    sp = json.load(open(os.path.join(C.RUNS, "splits.json")))
    ex = {}
    with open(os.path.join(C.DATA, "instruct.jsonl")) as f:
        for line in f:
            r = json.loads(line); ex[r["i"]] = r
    held = [ex[i] for i in sp["heldout"]]
    pool = [ex[i] for i in sp["train"]]
    rng = random.Random(PROBE_SEED)
    order = list(range(len(pool))); rng.shuffle(order)
    probe = [pool[i] for i in order[:200]]
    rest = [pool[i] for i in order[200:]]
    return held, probe, rest


def plain_text(r):
    return "Words: " + ", ".join(r["words"]) + "\nStory: " + r["story"].strip()


def packed_windows(examples, seed):
    """The examples as one stream (each preceded by <|endoftext|>), shuffled once, cut into 257-token windows."""
    rng = random.Random(seed)
    ex = list(examples); rng.shuffle(ex)
    ids = []
    for r in ex:
        ids += [C.EOT] + C.encode(plain_text(r))
    n = (len(ids) - 1) // C.CTX
    a = np.array(ids[:n * C.CTX + 1], dtype=np.int64)
    return np.stack([a[i * C.CTX:i * C.CTX + C.CTX + 1] for i in range(n)]), len(ids)


@torch.no_grad()
def words_eval(model, sets, per_prompt=4):
    out = {}
    for name, exs in sets.items():
        prompts, meta = [], []
        for p, r in enumerate(exs):
            ids = [C.EOT] + C.encode("Words: " + ", ".join(r["words"]) + "\nStory:")
            for k in range(per_prompt):
                prompts.append(ids); meta.append((p, k))
        outs = []
        for b0 in range(0, len(prompts), 400):
            outs += C.sample(model, prompts[b0:b0 + 400], temperature=0.8, seeds=[1000 * p + k for p, k in meta[b0:b0 + 400]])
        wu, a3, lens, texts = 0.0, 0, [], []
        for (p, k), ids in zip(meta, outs):
            t = C.story_of(ids)
            u, al = C.word_score(exs[p]["words"], t)
            wu += u; a3 += al; lens.append(len(ids))
            if k == 0 and p < 3:
                texts.append({"words": exs[p]["words"], "text": t})
        n = len(outs)
        out[name] = {"word_use": round(wu / n, 4), "all_three": round(a3 / n, 4), "answer_tokens": round(sum(lens) / n, 1),
                     "examples": texts}
    model.train()
    return out


def eval_model(model, sets, items, full=True):
    r = {"heldout_loss": round(C.heldout_loss(model, None if full else 512), 5)}
    r["cloze"] = cloze.score(model, items)
    r["words"] = words_eval(model, sets)
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", default="wren")
    ap.add_argument("--tag", required=True)
    ap.add_argument("--trunk-steps", type=int, default=4000)
    ap.add_argument("--branch-steps", type=int, default=1000)
    ap.add_argument("--q", type=float, default=0.25, help="share of each branch batch taken from the Words-task pool")
    ap.add_argument("--batch", type=int, default=64)
    ap.add_argument("--lr", type=float, default=None)
    ap.add_argument("--warmup", type=int, default=300)
    ap.add_argument("--evals", default="", help="trunk steps at which to evaluate (comma list)")
    ap.add_argument("--branches", default="stable,decay,data,both,contam")
    ap.add_argument("--full-evals", action="store_true", help="trunk checkpoints on the full validation split")
    a = ap.parse_args()
    C.set_deterministic()
    dev = "cuda"
    peak = a.lr or {"pip": 3e-3, "wren": 3e-3, "finch": 2e-3, "robin": 1.5e-3}[a.size]
    t0 = time.time()
    held, probe, rest = words_sets()
    sets = {"heldout": held, "probe": probe}
    items = cloze.items()
    pool_clean, ntok_clean = packed_windows(rest, 11)
    pool_contam, ntok_contam = packed_windows(rest + held, 11)
    tr = C.load_bin("train")
    n_win = (len(tr) - 1) // C.CTX
    perm = np.random.default_rng(0).permutation(n_win)
    B = a.batch
    assert (a.trunk_steps + a.branch_steps) * B <= n_win
    nq = int(round(a.q * B))
    evals_at = {int(x) for x in a.evals.split(",") if x}

    def batch_at(k, pool=None, pk=0):
        ix = perm[k * B:(k + 1) * B]
        xy = np.stack([tr[i * C.CTX:i * C.CTX + C.CTX + 1].astype(np.int64) for i in ix])
        if pool is not None and nq:
            j = [(pk * nq + t) % len(pool) for t in range(nq)]
            xy[:nq] = pool[j]
        return torch.from_numpy(xy).to(dev, non_blocking=True)

    model = C.build(a.size, dev, 0)
    opt = torch.optim.AdamW(param_groups(model, 0.1), lr=peak, betas=(0.9, 0.95), eps=1e-8, fused=True)
    amp = torch.autocast("cuda", dtype=torch.bfloat16)
    log = {"tag": a.tag, "size": a.size, "params": C.n_params(a.size)["total"], "config": vars(a) | {"peak_lr": peak},
           "pool": {"examples_clean": len(rest), "tokens_clean": ntok_clean, "windows_clean": len(pool_clean),
                    "examples_contam": len(rest) + len(held), "tokens_contam": ntok_contam,
                    "words_windows_per_batch": nq, "words_tokens_per_branch": nq * C.CTX * a.branch_steps,
                    "epochs_of_pool_per_branch": round(nq * a.branch_steps / len(pool_clean), 2)},
           "trunk": {"rows": [], "evals": []}, "branches": {}}

    def step_once(xy, lr):
        for g in opt.param_groups:
            g["lr"] = lr
        with amp:
            loss = model(xy[:, :-1], xy[:, 1:])[1]
        loss.backward()
        gn = torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step(); opt.zero_grad(set_to_none=True)
        return loss.item(), gn.item()

    acc = 0.0
    for k in range(a.trunk_steps):
        lr = peak * (k + 1) / a.warmup if k < a.warmup else peak
        l, _ = step_once(batch_at(k), lr)
        acc += l
        if (k + 1) % 100 == 0:
            log["trunk"]["rows"].append({"step": k + 1, "lr": lr, "loss": round(acc / 100, 5)}); acc = 0.0
        if (k + 1) in evals_at and (k + 1) != a.trunk_steps:
            e = eval_model(model, sets, items, full=a.full_evals); e["step"] = k + 1; e["tokens"] = (k + 1) * B * C.CTX
            log["trunk"]["evals"].append(e)
            print("trunk", k + 1, e["heldout_loss"], e["cloze"]["acc_sum"], e["words"]["heldout"]["all_three"], round(time.time() - t0), "s", flush=True)
    state = {"model": copy.deepcopy(model.state_dict()), "opt": copy.deepcopy(opt.state_dict())}
    e = eval_model(model, sets, items); e["step"] = a.trunk_steps; e["tokens"] = a.trunk_steps * B * C.CTX
    log["trunk"]["evals"].append(e)
    print("trunk end", e["heldout_loss"], e["cloze"]["acc_sum"], e["words"]["heldout"]["all_three"], round(time.time() - t0), "s", flush=True)

    for name in [b for b in a.branches.split(",") if b]:
        model.load_state_dict(state["model"]); opt.load_state_dict(state["opt"])
        pool = {"stable": None, "decay": None, "data": pool_clean, "both": pool_clean, "contam": pool_contam}[name]
        decay = name in ("decay", "both", "contam")
        rows, acc = [], 0.0
        for j in range(a.branch_steps):
            lr = peak * (1 - (j + 1) / a.branch_steps) if decay else peak
            l, _ = step_once(batch_at(a.trunk_steps + j, pool, j), lr)
            acc += l
            if (j + 1) % 100 == 0:
                rows.append({"step": a.trunk_steps + j + 1, "lr": lr, "loss": round(acc / 100, 5)}); acc = 0.0
        e = eval_model(model, sets, items)
        log["branches"][name] = {"rows": rows, "eval": e}
        print(name, e["heldout_loss"], e["cloze"], {k: v["all_three"] for k, v in e["words"].items()}, round(time.time() - t0), "s", flush=True)
        C.save_weights(model, f"l7-{a.tag}-{name}", {"size": a.size, "run": f"lesson 7 anneal {a.tag} {name}"})
    log["wall_s"] = round(time.time() - t0, 1)
    C.write_json(os.path.join(HERE, "runs", f"anneal_{a.tag}.json"), log)
    print("done", log["wall_s"], "s")


if __name__ == "__main__":
    main()
