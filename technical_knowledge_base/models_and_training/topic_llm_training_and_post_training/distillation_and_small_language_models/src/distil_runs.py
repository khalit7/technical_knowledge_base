"""distil_runs.py: lesson 14's runs. owl (88M) is pretrained once as the teacher (owl-base); pip (1.35M) is then
trained from random weights on the same TinyStories windows, either on the labels (the next token in the text) or
by distillation (matching the teacher's next-token distribution), at the same tokens and steps.

  P=<the course venv python (see the world README)>
  $P distil_runs.py train <name> [options]   # one run; checkpoint l14-<name> outside the repo, log out/runs/<name>.json
  $P distil_runs.py gen --tokens N           # owl-base writes N tokens of stories (temperature 1.0): the sequence-level data
  $P distil_runs.py kl <name>                # fill in a finished run's KL to owl-base (runs made before owl-base existed)
  $P distil_runs.py queue <file>             # run the lines of a queue file in order (run.sh runs it under the bench lock)

The loop is the world's pretrain.py loop (src/world/pretrain.py; lr_at and param_groups imported, not copied):
non-overlapping windows of 257 tokens shuffled once with the seed, batch 64 x 256 tokens, AdamW (0.9, 0.95), weight
decay 0.1 on matrices, warmup 300 steps then cosine to 10%, clipping at 1.0, bf16 autocast. With --size owl and no
teacher it is the canonical pretraining recipe (owl-base). Options:
  --size S          the student size (default pip)
  --tokens N        training tokens (default: one epoch)
  --lr X            peak learning rate (default by size, as pretrain.py: pip 3e-3, owl 6e-4)
  --seed K          seed of the weights' initialisation and of the data order
  --teacher NAME    distil from this checkpoint (loaded frozen); without it the student trains on the labels
  --teacher-name X  distil from checkpoint X instead of owl-base (the KL measure stays against owl-base)
  --alpha A         weight of the distillation term; 1 - A goes to the label loss (default 1: distillation only)
  --temp T          temperature: both distributions are softened by dividing logits by T; the term is multiplied by T^2
  --topk K          keep only the teacher's K most likely tokens (renormalised): what a stored top-K logit file gives
  --target sample   with --teacher: train on one token drawn from owl's distribution at each position (cross-entropy),
                    instead of the whole distribution: owl's labels, one sample each, on the same text
  --data seq        train on owl-base's own stories (gen) instead of TinyStories: sequence-level distillation
Every run's final measures, on all of TinyStories validation (4,883,843 tokens, 19,003 windows): held-out loss (the
cross-entropy against the real next tokens, nats per token) and, when owl-base exists, the KL from owl-base's
distribution to the run's, averaged over the same positions (how far the student is from the teacher).
"""
import argparse, json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.normpath(os.path.join(HERE, "../../src/world"))
sys.path.insert(0, WORLD)
import numpy as np  # noqa: E402
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402

import common as C  # noqa: E402
from pretrain import lr_at, param_groups, sha_state  # noqa: E402

OUT = os.path.join(HERE, "out", "runs")
SEQ = os.environ.get("L14_SEQ", os.path.join(C.KB, "l14", "owl_samples.bin"))   # owl-base's stories, uint16, outside the repo
TEACHER = os.environ.get("L14_TEACHER", "owl-base")  # an override only for smoke tests


def ckpt(name):
    return "l14-" + name


def kd_loss(s_logits, t_logits, temp, topk=None):
    """KL(teacher_T || student_T) per position, times T^2, averaged over positions (float32)."""
    t = t_logits.float() / temp
    s = s_logits.float() / temp
    if topk:
        v, i = t.topk(topk, dim=-1)
        t = torch.full_like(t, float("-inf")).scatter(-1, i, v)
    tp = F.softmax(t, -1)
    tlp = F.log_softmax(t, -1)
    slp = F.log_softmax(s, -1)
    kl = (tp * (torch.where(tp > 0, tlp, torch.zeros_like(tlp)) - slp)).sum(-1)
    return kl.mean() * temp * temp


@torch.no_grad()
def measures(model, teacher=None, batch=128):
    """Held-out loss on all of TinyStories validation, and KL(teacher || model) at temperature 1 on the same positions."""
    model.eval()
    va = C.load_bin("val")
    n = (len(va) - 1) // C.CTX
    ce = kl = 0.0
    cnt = 0
    for b0 in range(0, n, batch):
        ix = range(b0, min(n, b0 + batch))
        xy = torch.from_numpy(np.stack([va[i * C.CTX:i * C.CTX + C.CTX + 1].astype(np.int64) for i in ix])).cuda()
        with torch.autocast("cuda", dtype=torch.bfloat16):
            lg = model(xy[:, :-1])[0]
            tl = teacher(xy[:, :-1])[0] if teacher is not None else None
        lg = lg.float().reshape(-1, C.VOCAB)
        ce += F.cross_entropy(lg, xy[:, 1:].reshape(-1), reduction="sum").item()
        if tl is not None:
            tl = tl.float().reshape(-1, C.VOCAB)
            kl += F.kl_div(F.log_softmax(lg, -1), F.log_softmax(tl, -1), log_target=True, reduction="sum").item()
        cnt += xy[:, 1:].numel()
    model.train()
    return ce / cnt, (kl / cnt if teacher is not None else None)


def train(a):
    C.set_deterministic()
    dev = "cuda"
    default_lr = {"pip": 3e-3, "wren": 3e-3, "finch": 2e-3, "robin": 1.5e-3, "owl": 6e-4, "heron": 4e-4}
    peak = a.lr or default_lr[a.size]
    tr = np.memmap(SEQ, dtype=np.uint16, mode="r") if a.data == "seq" else C.load_bin("train")
    n_win = (len(tr) - 1) // C.CTX
    perm = np.random.default_rng(a.seed).permutation(n_win)
    tok_per_step = a.batch * C.CTX
    total = int((a.tokens or n_win * C.CTX) // tok_per_step)
    if total > n_win // a.batch:
        raise SystemExit(f"{a.name}: {total} steps need more than one epoch of the data ({n_win // a.batch} steps)")
    model = C.build(a.size, dev, a.seed)
    teacher = C.load(a.teacher_name or TEACHER, dev) if a.teacher else None
    if teacher is not None:
        for p in teacher.parameters():
            p.requires_grad_(False)
    gen = torch.Generator(device=dev).manual_seed(12345 + a.seed)
    opt = torch.optim.AdamW(param_groups(model, 0.1), lr=peak, betas=(0.9, 0.95), eps=1e-8, fused=True)
    amp = torch.autocast("cuda", dtype=torch.bfloat16)
    pc = C.n_params(a.size)
    log = {"name": a.name, "size": a.size, "params": pc["total"],
           "config": vars(a) | {"peak_lr": peak, "steps": total, "tokens_per_step": tok_per_step,
                                "tokens": total * tok_per_step, "torch": torch.__version__,
                                "gpu": torch.cuda.get_device_name()},
           "rows": [], "evals": []}
    print(a.name, a.size, pc["total"], "params", total, "steps", flush=True)
    acc = {"loss": 0.0, "ce": 0.0, "kd": 0.0}
    nacc, t0, t_last, tok_last = 0, time.time(), time.time(), 0
    eval_at = set(int(total * f) for f in (0.125, 0.25, 0.5)) if a.curve else set()
    for step in range(total):
        lr = lr_at(step, total, peak, 300, "cosine")
        for g in opt.param_groups:
            g["lr"] = lr
        ix = perm[step * a.batch:(step + 1) * a.batch]
        xy = torch.from_numpy(np.stack([tr[i * C.CTX:i * C.CTX + C.CTX + 1].astype(np.int64) for i in ix])).to(dev)
        with amp:
            logits = model(xy[:, :-1])[0]
            if teacher is not None:
                with torch.no_grad():
                    tlog = teacher(xy[:, :-1])[0]
        ce = F.cross_entropy(logits.float().reshape(-1, C.VOCAB), xy[:, 1:].reshape(-1))
        if teacher is not None and a.target == "sample":   # one draw from owl's distribution replaces each label
            with torch.no_grad():
                drawn = torch.multinomial(F.softmax(tlog.float().reshape(-1, C.VOCAB), -1), 1, generator=gen)[:, 0]
            kd = F.cross_entropy(logits.float().reshape(-1, C.VOCAB), drawn)
            loss = kd
        elif teacher is not None:
            kd = kd_loss(logits.reshape(-1, C.VOCAB), tlog.reshape(-1, C.VOCAB), a.temp, a.topk)
            loss = a.alpha * kd + (1 - a.alpha) * ce if a.alpha < 1 else kd
        else:
            kd = torch.zeros(())
            loss = ce
        loss.backward()
        gn = torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step(); opt.zero_grad(set_to_none=True)
        acc["loss"] += loss.item(); acc["ce"] += ce.item(); acc["kd"] += kd.item(); nacc += 1
        if (step + 1) % 100 == 0 or step == total - 1:
            torch.cuda.synchronize(); now = time.time()
            done = (step + 1) * tok_per_step
            log["rows"].append({"step": step + 1, "tokens": done, "lr": lr,
                                **{k: round(v / nacc, 5) for k, v in acc.items()},
                                "grad_norm": round(gn.item(), 4), "tok_per_s": round((done - tok_last) / (now - t_last))})
            acc = {k: 0.0 for k in acc}; nacc, t_last, tok_last = 0, now, done
        if step + 1 in eval_at:
            log["evals"].append({"step": step + 1, "tokens": (step + 1) * tok_per_step,
                                 "heldout_loss_512": round(C.heldout_loss(model, 512), 5)})
            print(log["rows"][-1], log["evals"][-1], flush=True)
    log["wall_s"] = round(time.time() - t0, 1)
    if teacher is not None and not a.teacher_name:
        ref = teacher
    elif os.path.exists(os.path.join(C.CKPT, TEACHER + ".pt")) and a.size != "owl":
        ref = C.load(TEACHER, dev)
    else:
        ref = None
    hl, kl = measures(model, ref)
    log["heldout_loss"] = round(hl, 5)
    log["kl_to_owl"] = round(kl, 5) if kl is not None else None
    log["heldout_loss_512"] = round(C.heldout_loss(model, 512), 5)
    log["peak_mem_gb"] = round(torch.cuda.max_memory_allocated() / 1e9, 2)
    C.save_weights(model, ckpt(a.name) if a.name != TEACHER else TEACHER, {"size": a.size, "run": a.name})
    log["weights_sha256"] = sha_state(model)
    os.makedirs(OUT, exist_ok=True)
    json.dump(log, open(os.path.join(OUT, a.name + ".json"), "w"), indent=1)
    print("done", a.name, "heldout", log["heldout_loss"], "kl", log["kl_to_owl"], log["wall_s"], "s", flush=True)


@torch.no_grad()
def gen(a):
    """owl-base writes stories from <|endoftext|> at temperature 1.0 (its own distribution, unsoftened), each up to
    256 tokens; they are packed like the training data (each story preceded by <|endoftext|>) until N tokens."""
    C.set_deterministic()
    teacher = C.load(TEACHER, "cuda")
    os.makedirs(os.path.dirname(SEQ), exist_ok=True)
    buf, n, k, t0, lens, ended = [], 0, 0, time.time(), [], 0
    while n < a.tokens:
        outs = C.sample(teacher, [[C.EOT]] * a.gbatch, temperature=1.0, seed=1000 + k, stop=(C.EOT,), batch=a.gbatch)
        for s in outs:
            body = [t for t in s if t != C.EOT]
            ended += int(len(s) > 0 and s[-1] == C.EOT)
            lens.append(len(body))
            buf.append(np.array([C.EOT] + body, dtype=np.uint16)); n += len(body) + 1
        k += 1
        print(k, n, round(time.time() - t0), "s", flush=True)
    arr = np.concatenate(buf)
    arr.tofile(SEQ)
    summ = {"tokens": int(len(arr)), "stories": len(lens), "mean_story_tokens": round(float(np.mean(lens)), 1),
            "ended_by_itself": round(ended / len(lens), 4), "temperature": 1.0, "batches": k, "batch": a.gbatch,
            "wall_s": round(time.time() - t0, 1),
            "first_stories": [C.decode(list(b[1:])) for b in buf[:3]]}
    os.makedirs(OUT, exist_ok=True)
    json.dump(summ, open(os.path.join(OUT, "owl_samples.json"), "w"), indent=1)
    print(summ, flush=True)


def parser():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd")
    ap.add_argument("name", nargs="?")
    ap.add_argument("--size", default="pip")
    ap.add_argument("--tokens", type=float, default=None)
    ap.add_argument("--batch", type=int, default=64)
    ap.add_argument("--lr", type=float, default=None)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--teacher", action="store_true")
    ap.add_argument("--teacher-name", default=None, help="another checkpoint as the teacher (default owl-base); KL is still measured to owl-base")
    ap.add_argument("--alpha", type=float, default=1.0)
    ap.add_argument("--temp", type=float, default=1.0)
    ap.add_argument("--topk", type=int, default=None)
    ap.add_argument("--data", default="text", choices=["text", "seq"])
    ap.add_argument("--target", default="dist", choices=["dist", "sample"], help="with --teacher: its whole distribution, or one token drawn from it per position")
    ap.add_argument("--curve", action="store_true", help="quick held-out estimates at 1/8, 1/4, 1/2 of the run")
    ap.add_argument("--gbatch", type=int, default=512)
    return ap


def main(argv=None):
    a = parser().parse_args(argv)
    if a.cmd == "train":
        if os.path.exists(os.path.join(OUT, a.name + ".json")) and not os.environ.get("FORCE"):
            print("skip (done)", a.name); return
        train(a)
    elif a.cmd == "gen":
        gen(a)
    elif a.cmd == "kl":       # fill kl_to_owl for a finished run trained before owl-base existed
        f = os.path.join(OUT, a.name + ".json"); log = json.load(open(f))
        if log.get("kl_to_owl") is None:
            m = C.load(ckpt(a.name)); m.train()
            hl, kl = measures(m, C.load(TEACHER))
            assert abs(hl - log["heldout_loss"]) < 1e-4, (hl, log["heldout_loss"])
            log["kl_to_owl"] = round(kl, 5); json.dump(log, open(f, "w"), indent=1); print(a.name, "kl", log["kl_to_owl"])
    elif a.cmd == "queue":
        for line in open(a.name):
            line = line.split("#")[0].strip()
            if line:
                print("==>", line, flush=True)
                main(line.split())
                torch.cuda.empty_cache()


if __name__ == "__main__":
    main()
