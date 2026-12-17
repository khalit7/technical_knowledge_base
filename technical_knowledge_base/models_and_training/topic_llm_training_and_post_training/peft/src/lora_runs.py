"""lora_runs.py: lesson 9's runs on robin, each one change from the world's canonical SFT run (src/world/sft.py).

  P=~/kb_data/llm_training/venv/bin/python
  $P lora_runs.py train <name> --rank R --lr X [--alpha 16] [--targets all|attn|qv|mlp] [--chat-rows] [--seed S]
  $P lora_runs.py train <name> --full [--lr X]       # full fine-tuning through this script (reproduces robin-sft bit for bit)
  $P lora_runs.py eval <name> ...                    # the world's evaluate.py on the merged checkpoint l9-<name>
  $P lora_runs.py mergecheck <name>                  # merged against unmerged: logits and the 800 evaluation answers
  $P lora_runs.py spectra                            # singular values of robin-sft minus robin-base, every matrix
  $P lora_runs.py merges                             # model merging: robin-base + lam * (robin-sft - robin-base), a soup, TIES
  $P lora_runs.py queue <file>                       # run the commands listed in a file, one per line (run.sh uses it)

The SFT data, batches, schedule and loss are the world's sft.py, imported, not copied: 2 epochs of the 13,259
training-pool examples, batch 32, 50 warmup steps then cosine to 10% of the peak rate, AdamW (0.9, 0.95), gradient
clipping at 1.0, answer-only loss, seed 0. What a LoRA run changes:
  * every targeted nn.Linear of the 8 blocks is frozen and wrapped: h = W x + (alpha / r) * B (A x), A (r x d_in)
    Kaiming-uniform as in the PEFT library, B (d_out x r) zeros, so the model starts exactly at robin-base;
  * the frozen linear weights are stored in bf16 (the matrix multiplications already run in bf16 under autocast,
    so the forward pass is unchanged); embeddings, positions and layer norms stay fp32 and frozen;
  * AdamW without weight decay on A and B (decay would pull the learned change itself towards zero; the usual
    LoRA setting); --chat-rows also trains the three reserved chat-token rows of the (tied) embedding table.
Logs go to this page's src/out/; adapters to ~/kb_data/llm_training/l9/; merged checkpoints to the world's checkpoint
folder with the prefix l9- (so the world's evaluate.py can load them by name). The world's files are not modified.
"""
import argparse, json, math, os, random, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.normpath(os.path.join(HERE, "../../src/world"))
sys.path.insert(0, WORLD)
import torch  # noqa: E402
import torch.nn as nn  # noqa: E402

import common as C  # noqa: E402
import sft as S  # noqa: E402
from pretrain import lr_at, param_groups, sha_state  # noqa: E402

OUT = os.path.join(HERE, "out")
ADP = os.path.join(C.KB, "l9")
_world_write = C.write_json


def _write_here(path, obj):
    """Redirect the world scripts' logs into this page's out/ (the world's runs/ stays untouched)."""
    _world_write(os.path.join(OUT, os.path.basename(path)), obj)


C.write_json = _write_here
TARGETS = {"all": ["q", "k", "v", "o", "up", "down"], "attn": ["q", "k", "v", "o"], "qv": ["q", "v"], "mlp": ["up", "down"]}


class LoRALinear(nn.Module):
    """A frozen nn.Linear plus a trainable low-rank change: h = W x + (alpha / r) * B (A x)."""

    def __init__(self, base, r, alpha):
        super().__init__()
        self.base = base
        self.base.weight.requires_grad_(False)
        self.base.weight.data = self.base.weight.data.to(torch.bfloat16)   # frozen: 2 bytes per weight
        self.r, self.scale = r, alpha / r
        self.A = nn.Parameter(torch.empty(r, base.in_features, device=base.weight.device))
        self.B = nn.Parameter(torch.zeros(base.out_features, r, device=base.weight.device))
        nn.init.kaiming_uniform_(self.A, a=math.sqrt(5))                   # PEFT's initialisation of A

    def forward(self, x):
        return self.base(x) + (x @ self.A.t() @ self.B.t()) * self.scale

    def delta(self):
        return (self.B.detach().float() @ self.A.detach().float()) * self.scale


def linears(model, targets):
    for li, b in enumerate(model.blocks):
        for nm in targets:
            parent = b.mix if nm in ("q", "k", "v", "o") else b.ffn
            yield li, nm, parent


def add_lora(model, r, alpha, targets):
    for p in model.parameters():
        p.requires_grad_(False)
    for li, nm, parent in linears(model, targets):
        setattr(parent, nm, LoRALinear(getattr(parent, nm), r, alpha))
    return model


def lora_modules(model):
    return [(n, m) for n, m in model.named_modules() if isinstance(m, LoRALinear)]


def merged_state(model, base_name):
    """The merged checkpoint: robin-base's fp32 weights with (alpha / r) B A added to each adapted matrix."""
    sd = C.load(base_name, "cpu").state_dict()
    for n, m in lora_modules(model):
        key = n + ".weight"                      # blocks.3.mix.q -> blocks.3.mix.q.weight
        sd[key] = sd[key] + m.delta().cpu()
    if model.wte.weight.requires_grad:           # --chat-rows: the trained rows of the tied table
        sd["wte.weight"] = model.wte.weight.detach().float().cpu().clone()
        sd["lm_head.weight"] = sd["wte.weight"]
    return sd


def ckpt_name(name):
    return "l9-" + name


def train(a):
    C.set_deterministic()
    dev = "cuda"
    torch.manual_seed(a.seed)
    torch.cuda.reset_peak_memory_stats()
    model = C.load(a.init, dev).train()
    torch.manual_seed(a.seed)
    if a.full:
        groups = param_groups(model, a.wd)
        trainable = sum(p.numel() for p in model.parameters())
    else:
        add_lora(model, a.rank, a.alpha, TARGETS[a.targets])
        params = [p for n, m in lora_modules(model) for p in (m.A, m.B)]
        groups = [{"params": params, "weight_decay": 0.0}]
        trainable = sum(p.numel() for p in params)
        if a.chat_rows:
            w = model.wte.weight
            w.requires_grad_(True)
            keep = torch.zeros(w.shape[0], 1, device=dev); keep[[C.USER, C.ASSISTANT, C.END]] = 1
            w.register_hook(lambda g: g * keep)  # only the three chat rows get a gradient (Adam then moves only them)
            groups.append({"params": [w], "weight_decay": 0.0})
            trainable += 3 * w.shape[1]
    total_params = sum(p.numel() for p in {id(p): p for p in model.parameters()}.values())
    pool = S.load_pool()
    data = [C.chat_example(e["words"], e["story"]) for e in pool]
    steps_per_epoch = len(data) // a.batch
    total = steps_per_epoch * a.epochs
    opt = torch.optim.AdamW(groups, lr=a.lr, betas=(0.9, 0.95), fused=True)
    opt_params = list(model.parameters()) if a.full else [p for g in groups for p in g["params"]]  # sft.py clips over model.parameters()
    model_bytes = sum(p.numel() * p.element_size() for p in {id(p): p for p in model.parameters()}.values())
    log = {"name": a.name, "init": a.init, "config": vars(a) | {"examples": len(data), "steps": total},
           "trainable": trainable, "total_params": total_params, "rows": []}
    rng = random.Random(a.seed)
    t0, step, acc, nacc = time.time(), 0, 0.0, 0
    torch.cuda.synchronize(); torch.cuda.reset_peak_memory_stats()
    for ep in range(a.epochs):
        order = list(range(len(data))); rng.shuffle(order)
        for b in range(steps_per_epoch):
            lr = lr_at(step, total, a.lr, a.warmup, "cosine")
            for g in opt.param_groups:
                g["lr"] = lr
            bb = [data[i] for i in order[b * a.batch:(b + 1) * a.batch]]
            x, y, m = S.pad_batch([s for s, _ in bb], [k for _, k in bb], dev)
            loss = S.masked_loss(model, x, y, m)
            loss.backward()
            gn = torch.nn.utils.clip_grad_norm_(opt_params, 1.0)
            opt.step(); opt.zero_grad(set_to_none=True)
            acc += loss.item(); nacc += 1; step += 1
            if step == 3:   # memory after Adam's state exists: what every later step holds between steps
                torch.cuda.synchronize()
                log["mem_after_step3_gb"] = round(torch.cuda.memory_allocated() / 1e9, 4)
            if step % a.log_every == 0 or step == total:
                log["rows"].append({"step": step, "epoch": ep + 1, "lr": lr, "loss": round(acc / nacc, 5), "grad_norm": round(gn.item(), 4)})
                acc, nacc = 0.0, 0
    torch.cuda.synchronize()
    log["wall_s"] = round(time.time() - t0, 1)
    log["peak_gb"] = round(torch.cuda.max_memory_allocated() / 1e9, 4)
    log["model_bytes"] = model_bytes
    log["opt_state_bytes"] = sum(t.numel() * t.element_size() for st in opt.state.values() for t in st.values() if torch.is_tensor(t) and t.dim() > 0)
    model.eval()
    held = S.load_pool("heldout")
    with torch.no_grad():
        ex = [C.chat_example(e["words"], e["story"]) for e in held]
        x, y, m = S.pad_batch([s for s, _ in ex], [k for _, k in ex], dev)
        log["heldout_answer_loss"] = round(S.masked_loss(model, x, y, m).item(), 5)
    os.makedirs(ADP, exist_ok=True)
    if a.full:
        sd = {k: v.detach().float().cpu() for k, v in model.state_dict().items()}
        log["weights_sha256"] = sha_state(model)
    else:
        adapter = {n: {"A": m.A.detach().cpu(), "B": m.B.detach().cpu(), "scale": m.scale} for n, m in lora_modules(model)}
        if a.chat_rows:
            adapter["chat_rows"] = model.wte.weight.detach()[[C.USER, C.ASSISTANT, C.END]].cpu()
        torch.save(adapter, os.path.join(ADP, a.name + ".adapter.pt"))
        log["adapter_bytes_bf16"] = 2 * trainable
        sd = merged_state(model, a.init)
    C.save_weights(type("M", (), {"state_dict": lambda self: sd})(), ckpt_name(a.name),
                   {"size": "robin", "run": a.name, "init": a.init})
    C.write_json(os.path.join(OUT, a.name + ".json"), log)
    print("done", a.name, "trainable", trainable, log["rows"][-1], "held-out answer loss", log["heldout_answer_loss"],
          "peak", log["peak_gb"], "GB", log["wall_s"], "s", flush=True)
    del model, opt
    torch.cuda.empty_cache()


def evaluate(names):
    import evaluate as E
    E.main([n if n.startswith("robin-") or n.startswith("l8-") or n.startswith("l9-") else ckpt_name(n) for n in names])


def cmp(res, tag, lu, lm, m):
    d = (lu - lm).abs()
    res[f"max_logit_diff_{tag}"] = float(d.max())
    res[f"mean_logit_diff_{tag}"] = float(d.mean())
    res[f"logit_mean_abs_{tag}"] = float(lm.abs().mean())
    res[f"argmax_agree_{tag}"] = float((lu.argmax(-1) == lm.argmax(-1)).float()[m > 0].mean())


def mergecheck(name):
    """Build the unmerged LoRA model from the saved adapter, compare it with the merged checkpoint: the logits on the
    200 held-out chat examples, and the 800 evaluation answers (sampled with the same seeds by the world's evaluate.py)."""
    import evaluate as E
    C.set_deterministic()
    cfg = json.load(open(os.path.join(OUT, name + ".json")))["config"]
    ad = torch.load(os.path.join(ADP, name + ".adapter.pt"), weights_only=True)
    un = add_lora(C.load(cfg["init"]), cfg["rank"], cfg["alpha"], TARGETS[cfg["targets"]])
    for n, m in lora_modules(un):
        m.A.data.copy_(ad[n]["A"]); m.B.data.copy_(ad[n]["B"])
    if "chat_rows" in ad:
        un.wte.weight.data[[C.USER, C.ASSISTANT, C.END]] = ad["chat_rows"].cuda()
    un.eval()
    mg = C.load(ckpt_name(name))
    held = S.load_pool("heldout")
    ex = [C.chat_example(e["words"], e["story"]) for e in held]
    x, y, m = S.pad_batch([s for s, _ in ex], [k for _, k in ex], "cuda")
    res = {"name": name}
    with torch.no_grad():
        res["answer_loss_unmerged"] = round(S.masked_loss(un, x, y, m).item(), 5)
        res["answer_loss_merged"] = round(S.masked_loss(mg, x, y, m).item(), 5)
        with torch.autocast("cuda", dtype=torch.bfloat16):      # how both are run: matrix multiplications in bf16
            lu, lm = un(x)[0].float(), mg(x)[0].float()
        cmp(res, "bf16", lu, lm, m)
        orig = C.load(cfg["init"], "cpu").state_dict()           # fp32 everywhere, the base's original fp32 weights:
        for nm_, mm in lora_modules(un):                         # the two forms are then equal up to fp32 rounding
            mm.base.weight.data = orig[nm_ + ".weight"].cuda()
        cmp(res, "fp32", un(x)[0], mg(x)[0], m)
        for _, mm in lora_modules(un):
            mm.base.weight.data = mm.base.weight.data.to(torch.bfloat16)
    # the 800 answers of the unmerged model, sampled exactly as evaluate.py samples the merged one
    tag = "unmerged-" + name
    real_load = C.load
    C.load = lambda n, device="cuda": un if n == tag else real_load(n, device)
    E.main([tag])
    C.load = real_load
    a = [json.loads(l) for l in open(os.path.join(C.DATA, f"samples_{tag}.jsonl"))]
    b = [json.loads(l) for l in open(os.path.join(C.DATA, f"samples_{ckpt_name(name)}.jsonl"))]
    res["answers"] = len(a)
    res["answers_identical"] = sum(p["text"] == q["text"] for p, q in zip(a, b))
    eu = json.load(open(os.path.join(OUT, f"eval_{tag}.json"))); em = json.load(open(os.path.join(OUT, f"eval_{ckpt_name(name)}.json")))
    for k in ("heldout_loss", "word_use", "all_three", "answer_tokens", "ended"):
        res[k + "_unmerged"], res[k + "_merged"] = eu[k], em[k]
    C.write_json(os.path.join(OUT, f"mergecheck_{name}.json"), res)
    print(res, flush=True)


def spectra(names):
    """Full fine-tuning's change to every matrix of robin, robin-sft minus robin-base: singular values, the share of the
    change's squared size a rank-r matrix can hold (the top r singular values squared, over all of them), the rank needed
    for 90%, and the change's size relative to the weight. Also the same for the rank-16 LoRA run's merged change."""
    import numpy as np
    base, sft = C.load("robin-base", "cpu").state_dict(), C.load("robin-sft", "cpu").state_dict()
    others = {}
    for nm in names:
        p = os.path.join(C.CKPT, ckpt_name(nm) + ".pt")
        if os.path.exists(p):
            others[nm] = C.load(ckpt_name(nm), "cpu").state_dict()
    ranks = [1, 2, 4, 8, 16, 32, 64, 128, 256]
    out = {"ranks": ranks, "matrices": [], "others": {k: [] for k in others}}
    tot_d2, tot_w2 = 0.0, 0.0
    for k in sorted(base):
        if base[k].dim() != 2 or not k.startswith("blocks."):
            continue
        W, D = base[k].double(), (sft[k] - base[k]).double()
        s = torch.linalg.svdvals(D).numpy()
        s2 = s ** 2; cum = np.cumsum(s2) / s2.sum()
        li = int(k.split(".")[1]); nm = k.split(".")[3]
        tot_d2 += s2.sum(); tot_w2 += float((W ** 2).sum())
        out["matrices"].append({"key": k, "layer": li, "name": nm, "shape": list(D.shape),
                                "rel_change": float(D.norm() / W.norm()),
                                "share": {str(r): float(cum[r - 1]) for r in ranks if r <= len(s)},
                                "rank90": int(np.searchsorted(cum, 0.9) + 1), "rank50": int(np.searchsorted(cum, 0.5) + 1),
                                "sv": [round(float(v), 5) for v in s], "w_sv1": float(torch.linalg.svdvals(W)[0])})
        for on, osd in others.items():
            Dl = (osd[k] - base[k]).double()
            sl = torch.linalg.svdvals(Dl).numpy()
            # how much of full fine-tuning's change lies in the LoRA change's directions (column space), and vice versa
            U, _, Vh = torch.linalg.svd(Dl, full_matrices=False)
            r = int((sl > sl[0] * 1e-6).sum())
            Ur, Vr = U[:, :r], Vh[:r].T
            proj = Ur @ (Ur.T @ D @ Vr) @ Vr.T
            out["others"][on].append({"key": k, "rank_numerical": r, "rel_change": float(Dl.norm() / W.norm()),
                                      "full_change_in_lora_subspace": float((proj.norm() / D.norm()) ** 2),
                                      "cos_full_lora": float((D * Dl).sum() / (D.norm() * Dl.norm()))})
    out["all_rel_change"] = math.sqrt(tot_d2 / tot_w2)
    emb = (sft["wte.weight"] - base["wte.weight"]).double()
    out["embedding_rel_change"] = float(emb.norm() / base["wte.weight"].double().norm())
    out["chat_rows_change"] = [float(emb[i].norm()) for i in (C.USER, C.ASSISTANT, C.END)]
    out["other_rows_change_median"] = float(emb[:C.BASE_VOCAB].norm(dim=1).median())
    all_w = sum(float((base[k].double() ** 2).sum()) for k in base if k not in ("lm_head.weight",))
    all_d = sum(float(((sft[k] - base[k]).double() ** 2).sum()) for k in base if k not in ("lm_head.weight",))
    out["whole_model_rel_change"] = math.sqrt(all_d / all_w)
    C.write_json(os.path.join(OUT, "spectra.json"), out)
    med = lambda xs: float(np.median(xs))
    for nm in ("q", "k", "v", "o", "up", "down"):
        ms = [m for m in out["matrices"] if m["name"] == nm]
        print(nm, "rank90 median", med([m["rank90"] for m in ms]), "share r16", round(med([m["share"]["16"] for m in ms]), 3),
              "rel", round(med([m["rel_change"] for m in ms]), 4))
    print("blocks rel change", round(out["all_rel_change"], 4), "whole model", round(out["whole_model_rel_change"], 4))


def merges():
    """Model merging from robin-base: the task vector tau = robin-sft - robin-base, added with a scale lam; a soup (the plain
    average) of three full SFT runs that differ only in their seed (robin-sft, lesson 8's l8-seed1 and l8-seed2); and TIES
    on their three task vectors (keep each vector's largest 20% of entries, elect a sign per entry, average the agreeing ones)."""
    base = C.load("robin-base", "cpu").state_dict()
    runs = [C.load(n, "cpu").state_dict() for n in ("robin-sft", "l8-seed1", "l8-seed2")]
    keys = [k for k in base if k != "lm_head.weight"]

    def save(name, sd):
        sd = dict(sd); sd["lm_head.weight"] = sd["wte.weight"]
        C.save_weights(type("M", (), {"state_dict": lambda self: sd})(), ckpt_name(name), {"size": "robin", "run": name})

    for lam in (0.25, 0.5, 0.75, 1.25, 1.5):
        save(f"tv{int(lam * 100)}", {k: base[k] + lam * (runs[0][k] - base[k]) for k in keys})
    save("soup3", {k: sum(r[k] for r in runs) / 3 for k in keys})
    tv = {k: torch.stack([r[k] - base[k] for r in runs]) for k in keys}
    ties = {}
    for k in keys:
        t = tv[k].clone()
        if t[0].numel() > 1:
            flat = t.reshape(3, -1)
            thr = flat.abs().kthvalue(int(flat.shape[1] * 0.8), dim=1, keepdim=True).values
            flat = torch.where(flat.abs() >= thr, flat, torch.zeros_like(flat))
            sign = torch.sign(flat.sum(0, keepdim=True))
            agree = (torch.sign(flat) == sign) & (flat != 0)
            merged = (flat * agree).sum(0) / agree.sum(0).clamp(min=1)
            ties[k] = base[k] + merged.view_as(base[k])
        else:
            ties[k] = base[k] + t.mean(0)
    save("ties3", ties)
    print("saved merges", flush=True)


def truncate():
    """Is full fine-tuning's change mostly in its top directions? Each block matrix of robin-sft replaced by robin-base plus
    the best rank-k approximation of its change (top k singular directions, float64 SVD), k = 16 and 64; every other weight
    (embeddings with the chat-token rows, norms) kept at robin-sft's values. trunc0 keeps only those other changes."""
    base = C.load("robin-base", "cpu").state_dict()
    sft = C.load("robin-sft", "cpu").state_dict()
    keys = [k for k in base if k != "lm_head.weight"]
    for kk in (0, 16, 64):
        sd = {}
        for k in keys:
            if base[k].dim() == 2 and k.startswith("blocks."):
                D = (sft[k] - base[k]).double()
                if kk:
                    U, S_, Vh = torch.linalg.svd(D, full_matrices=False)
                    D = (U[:, :kk] * S_[:kk]) @ Vh[:kk]
                else:
                    D = torch.zeros_like(D)
                sd[k] = (base[k].double() + D).to(base[k].dtype)
            else:
                sd[k] = sft[k]
        sd["lm_head.weight"] = sd["wte.weight"]
        C.save_weights(type("M", (), {"state_dict": lambda self, sd=sd: sd})(), ckpt_name(f"trunc{kk}"), {"size": "robin", "run": f"trunc{kk}"})
    print("saved truncations", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd")
    ap.add_argument("names", nargs="*")
    ap.add_argument("--init", default="robin-base")
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--rank", type=int, default=16)
    ap.add_argument("--alpha", type=float, default=16.0)
    ap.add_argument("--targets", default="all", choices=list(TARGETS))
    ap.add_argument("--chat-rows", action="store_true")
    ap.add_argument("--epochs", type=int, default=2)
    ap.add_argument("--batch", type=int, default=32)
    ap.add_argument("--lr", type=float, default=3e-4)
    ap.add_argument("--warmup", type=int, default=50)
    ap.add_argument("--wd", type=float, default=0.1)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--log-every", type=int, default=20)
    a = ap.parse_args()
    if a.cmd == "train":
        a.name = a.names[0]; train(a)
    elif a.cmd == "eval":
        evaluate(a.names)
    elif a.cmd == "mergecheck":
        mergecheck(a.names[0])
    elif a.cmd == "spectra":
        spectra(a.names)
    elif a.cmd == "merges":
        merges()
    elif a.cmd == "truncate":
        truncate()
    elif a.cmd == "queue":
        import shlex, subprocess
        for line in open(a.names[0]):
            line = line.split("#")[0].strip()
            if not line:
                continue
            print(">>", line, flush=True)
            subprocess.run([sys.executable, "-u", os.path.abspath(__file__)] + shlex.split(line), check=False)
    else:
        raise SystemExit("unknown command " + a.cmd)


if __name__ == "__main__":
    main()
