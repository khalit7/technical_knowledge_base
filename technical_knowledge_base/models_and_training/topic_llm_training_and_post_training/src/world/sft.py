"""sft.py: supervised fine-tuning (standard SFT) of a pretrained checkpoint on the Words task.

  python sft.py                          # the canonical run: robin-base -> robin-sft
  python sft.py --no-mask --name x       # the same run with the loss on every token (prompt included)

Each training example is one chat (common.chat_example):
    <|user|>Words: dog, ball, happy<|assistant|>Once upon a time ... <|end|>
The loss is the usual next-token cross-entropy, but only on the answer: the story tokens and <|end|> (mask 1);
predicting the prompt is not graded (mask 0). Batches are padded on the right with <|endoftext|>, and padding is
masked too. All weights are updated (full fine-tuning); AdamW, linear warmup then cosine to 10%.
Data: the 'train' pool of runs/splits.json (never the 200 held-out prompts), shuffled with the seed each epoch.
Writes runs/<name>.json and <ckpt>/<name>.pt.
"""
import argparse, json, math, os, random, time

import torch
import torch.nn.functional as F

import common as C
from pretrain import lr_at, param_groups, sha_state


def load_pool(split="train"):
    sp = json.load(open(os.path.join(C.RUNS, "splits.json")))
    keep = set(sp[split])
    return [e for e in map(json.loads, open(os.path.join(C.DATA, "instruct.jsonl"))) if e["i"] in keep]


def pad_batch(seqs, masks, dev):
    """Right-pad to the longest: inputs ids[:-1], targets ids[1:], mask per target (padding is never graded)."""
    T = max(len(s) for s in seqs) - 1
    x = torch.full((len(seqs), T), C.EOT, dtype=torch.long)
    y = torch.full((len(seqs), T), C.EOT, dtype=torch.long)
    m = torch.zeros((len(seqs), T))
    for i, (s, k) in enumerate(zip(seqs, masks)):
        n = len(s) - 1
        x[i, :n] = torch.tensor(s[:-1]); y[i, :n] = torch.tensor(s[1:]); m[i, :n] = torch.tensor(k, dtype=torch.float)
    return x.to(dev), y.to(dev), m.to(dev)


def masked_loss(model, x, y, m):
    with torch.autocast("cuda", dtype=torch.bfloat16):
        logits = model(x)[0]
    l = F.cross_entropy(logits.float().reshape(-1, C.VOCAB), y.reshape(-1), reduction="none").view_as(m)
    return (l * m).sum() / m.sum()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--init", default="robin-base")
    ap.add_argument("--name", default="robin-sft")
    ap.add_argument("--epochs", type=int, default=2)
    ap.add_argument("--batch", type=int, default=32)
    ap.add_argument("--lr", type=float, default=3e-4)
    ap.add_argument("--warmup", type=int, default=50)
    ap.add_argument("--wd", type=float, default=0.1)
    ap.add_argument("--no-mask", action="store_true", help="grade every token, prompt included (the comparison run)")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--log-every", type=int, default=20)
    a = ap.parse_args()
    C.set_deterministic()
    dev = "cuda"
    torch.manual_seed(a.seed)
    model = C.load(a.init, dev).train()
    pool = load_pool()
    data = []
    for e in pool:
        ids, mask = C.chat_example(e["words"], e["story"])
        if a.no_mask:
            mask = [1] * (len(ids) - 1)
        data.append((ids, mask))
    steps_per_epoch = len(data) // a.batch
    total = steps_per_epoch * a.epochs
    opt = torch.optim.AdamW(param_groups(model, a.wd), lr=a.lr, betas=(0.9, 0.95), fused=True)
    log = {"name": a.name, "init": a.init, "config": vars(a) | {"examples": len(data), "steps": total,
           "answer_tokens": sum(sum(k) for _, k in data)}, "rows": []}
    rng = random.Random(a.seed)
    t0, step, acc, nacc = time.time(), 0, 0.0, 0
    chat_rows = lambda: model.wte.weight[[C.USER, C.ASSISTANT, C.END]].norm(dim=-1).tolist()
    log["chat_row_norms_before"] = [round(v, 4) for v in chat_rows()]
    for ep in range(a.epochs):
        order = list(range(len(data))); rng.shuffle(order)
        for b in range(steps_per_epoch):
            lr = lr_at(step, total, a.lr, a.warmup, "cosine")
            for g in opt.param_groups:
                g["lr"] = lr
            bb = [data[i] for i in order[b * a.batch:(b + 1) * a.batch]]
            x, y, m = pad_batch([s for s, _ in bb], [k for _, k in bb], dev)
            loss = masked_loss(model, x, y, m)
            loss.backward()
            gn = torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step(); opt.zero_grad(set_to_none=True)
            acc += loss.item(); nacc += 1; step += 1
            if step % a.log_every == 0 or step == total:
                log["rows"].append({"step": step, "epoch": ep + 1, "lr": lr, "loss": round(acc / nacc, 5), "grad_norm": round(gn.item(), 4)})
                acc, nacc = 0.0, 0
    log["chat_row_norms_after"] = [round(v, 4) for v in chat_rows()]
    log["wall_s"] = round(time.time() - t0, 1)
    model.eval()
    # answer-only loss on the 200 held-out examples (their gold stories), for the before/after table
    held = load_pool("heldout")
    with torch.no_grad():
        ex = [C.chat_example(e["words"], e["story"]) for e in held]
        x, y, m = pad_batch([s for s, _ in ex], [k for _, k in ex], dev)
        log["heldout_answer_loss"] = round(masked_loss(model, x, y, m).item(), 5)
    C.save_weights(model, a.name, {"size": "robin", "run": a.name, "init": a.init})
    log["weights_sha256"] = sha_state(model)
    C.write_json(os.path.join(C.RUNS, a.name + ".json"), log)
    print("done", a.name, log["rows"][-1], "held-out answer loss", log["heldout_answer_loss"], log["wall_s"], "s")


if __name__ == "__main__":
    main()
