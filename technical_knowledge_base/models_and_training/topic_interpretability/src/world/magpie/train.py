"""train.py: one magpie run, resumable, in holds of at most --max-minutes (default 22) so every GPU hold stays under 25.
  python train.py --name magpie_s0 --seed 0                        (magpie: 6 blocks, the whole stream, about 1.0B tokens)
  python train.py --name attn2_s3 --seed 3 --attn2 --tokens 3e8     (magpie-attn2)
Data: $IT_WORLD/magpie/data/stream_s<data-seed>.bin (data-seed defaults to the seed); step s reads rows s*512 .. s*512+511.
AdamW lr 1e-3, betas 0.9 and 0.95, weight decay 0.1 on matrices and embeddings, warmup 2% of steps, cosine to 1e-4,
bf16 autocast, torch.compile, deterministic algorithms. Checkpoints (weights only, float32): steps 0, 1, 2, 4, ..., 512,
then every --every steps (default 250), and the last step: $IT_WORLD/magpie/runs/<name>/ckpt_<step>.pt. resume.pt (with
optimizer state) is written when a hold ends and deleted when the run finishes. Logged every 50 steps: loss overall and
by corpus part (tinystories, person_facts, world_facts, ioi, induction, greater_than, brackets), lr; every 250 steps the
loss on 64 rows of TinyStories validation. Result: runs/<name>/log.json and, at the end, result.json.
Queue wrappers check result.json, not exit codes."""
import argparse, json, math, os, sys, time
import numpy as np, torch, torch.nn.functional as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Magpie, Config

IT = os.environ.get("IT_WORLD", os.path.expanduser("~/kb_data/interp/world"))
D = os.path.join(IT, "magpie", "data"); ROW, B = 257, 512
PARTS = ["tinystories", "person_facts", "world_facts", "ioi", "induction", "greater_than", "brackets"]

def schedule(total, every):
    s = {0} | {2 ** i for i in range(10)} | set(range(every, total, every)) | {total}
    return sorted(x for x in s if x <= total)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True); ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--data-seed", type=int); ap.add_argument("--attn2", action="store_true")
    ap.add_argument("--tokens", type=float, default=0); ap.add_argument("--max-minutes", type=float, default=22)
    ap.add_argument("--lr", type=float, default=1e-3); ap.add_argument("--every", type=int, default=250); ap.add_argument("--smoke", type=int, default=0)
    a = ap.parse_args(); ds = a.seed if a.data_seed is None else a.data_seed
    os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8"); torch.use_deterministic_algorithms(True)
    torch.backends.cuda.matmul.allow_tf32 = False
    out = os.path.join(IT, "magpie", "runs", a.name); os.makedirs(out, exist_ok=True)
    rows = np.memmap(os.path.join(D, f"stream_s{ds}.bin"), dtype=np.uint16, mode="r").reshape(-1, ROW)
    parts = np.memmap(os.path.join(D, f"parts_s{ds}.bin"), dtype=np.uint8, mode="r").reshape(-1, ROW)
    total = len(rows) // B
    if a.tokens: total = min(total, int(a.tokens // (B * (ROW - 1))))
    if a.smoke: total = a.smoke
    cfg = Config(n_layers=2, attn_only=True) if a.attn2 else Config()
    every = a.every; ck_steps = set(schedule(total, every))
    torch.manual_seed(a.seed); model = Magpie(cfg).cuda()
    decay = [p for n, p in model.named_parameters() if p.dim() >= 2]; nodecay = [p for n, p in model.named_parameters() if p.dim() < 2]
    opt = torch.optim.AdamW([dict(params=decay, weight_decay=0.1), dict(params=nodecay, weight_decay=0.0)], lr=a.lr, betas=(0.9, 0.95), fused=True)
    warm = max(1, int(0.02 * total))
    lr_at = lambda s: a.lr * (s + 1) / warm if s < warm else a.lr * (0.1 + 0.9 * 0.5 * (1 + math.cos(math.pi * (s - warm) / max(1, total - warm))))
    start, log = 0, []
    rp = os.path.join(out, "resume.pt")
    if os.path.exists(rp):
        ck = torch.load(rp, map_location="cuda"); model.load_state_dict(ck["model"]); opt.load_state_dict(ck["opt"])
        start, log = ck["step"], ck["log"]; print("resumed at", start, flush=True)
    meta = dict(name=a.name, seed=a.seed, data_seed=ds, cfg=cfg.__dict__, total_steps=total, batch=B, ctx=ROW - 1,
                tokens=total * B * (ROW - 1), lr=a.lr, warmup=warm, checkpoints=sorted(ck_steps),
                n_params=sum(p.numel() for p in model.parameters()), torch=torch.__version__)
    json.dump(meta, open(os.path.join(out, "meta.json"), "w"), indent=1)
    fwd = torch.compile(lambda t: model(t, fast=True))
    val = torch.from_numpy(np.fromfile(os.path.join(D, "ts_val.bin"), dtype=np.uint16)[: 64 * ROW].astype(np.int64)).view(64, ROW).cuda()
    def save(step):
        torch.save(dict(cfg=cfg.__dict__, model={k: v.detach().float().cpu() for k, v in model.state_dict().items()}, step=step),
                   os.path.join(out, f"ckpt_{step}.pt"))
    acc = torch.zeros(len(PARTS), 2, device="cuda", dtype=torch.float64); t0 = time.time()
    for step in range(start, total + 1):
        if step in ck_steps and not os.path.exists(os.path.join(out, f"ckpt_{step}.pt")): save(step)
        if (step % 250 == 0 or step == total) and not any(r["step"] == step and "val_ts" in r for r in log[-3:]):
            with torch.no_grad(), torch.autocast("cuda", torch.bfloat16):
                vl = F.cross_entropy(fwd(val[:, :-1]).float().flatten(0, 1), val[:, 1:].flatten()).item()
            log.append(dict(step=step, val_ts=round(vl, 5)))
        if step == total: break
        if time.time() - t0 > a.max_minutes * 60:
            torch.save(dict(model=model.state_dict(), opt=opt.state_dict(), step=step, log=log), rp)
            json.dump(dict(meta=meta, log=log), open(os.path.join(out, "log.json"), "w"))
            print("hold over at step", step, "; run again to resume", flush=True); return
        for g in opt.param_groups: g["lr"] = lr_at(step)
        x = torch.from_numpy(rows[step * B:(step + 1) * B].astype(np.int64)).cuda(non_blocking=True)
        pt = torch.from_numpy(parts[step * B:(step + 1) * B, 1:].astype(np.int64)).cuda(non_blocking=True)
        with torch.autocast("cuda", torch.bfloat16):
            lt = F.cross_entropy(fwd(x[:, :-1]).float().flatten(0, 1), x[:, 1:].flatten(), reduction="none")
        loss = lt.mean()
        opt.zero_grad(set_to_none=True); loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0); opt.step()
        with torch.no_grad():
            oh = F.one_hot(pt.flatten(), len(PARTS)).double()          # (bincount with weights has no deterministic kernel)
            acc[:, 0] += oh.T @ lt.detach().double(); acc[:, 1] += oh.sum(0)
        if (step + 1) % 50 == 0:
            a_ = acc.cpu(); row = dict(step=step + 1, lr=round(lr_at(step), 7), loss=round(loss.item(), 5),
                **{p: (round(a_[i, 0].item() / a_[i, 1].item(), 5) if a_[i, 1] > 0 else None) for i, p in enumerate(PARTS)})
            log.append(row); acc.zero_()
            if (step + 1) % 500 == 0: print(row, f"{time.time() - t0:.0f}s", flush=True)
    json.dump(dict(meta=meta, log=log), open(os.path.join(out, "log.json"), "w"))
    last = [r for r in log if "loss" in r][-1]
    json.dump(dict(meta=meta, final=last, final_val_ts=[r for r in log if "val_ts" in r][-1]), open(os.path.join(out, "result.json"), "w"), indent=1)
    if os.path.exists(rp): os.remove(rp)
    print("done", last, flush=True)

if __name__ == "__main__":
    main()
