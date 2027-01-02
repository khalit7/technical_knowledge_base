"""corpus.py (lesson 11): the READING TEXT and magpie's vectors on it.
  python corpus.py            -> ~/kb_data/interp/l11/acts/R_tokens.npy [4096, 256] (lesson 10's train_rows, seed 11011:
                                 magpie's training mix), and R_s<S>_st<STEP>.npy: the residual stream after block 3 at
                                 positions 1..255, float16, [4096, 255, 384], for seeds 0-2 at steps 7539 and 0.
Even rows are the labelling text (dashboards, the labeller's examples), odd rows the scoring text (detection)."""
import os, time, numpy as np, torch
from common import MD, BIG, HOOK, SEEDS, STEPS, ckpt, load_magpie

ROWS = 4096


def main():
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    if dev == "cpu": torch.set_num_threads(8)
    A = os.path.join(BIG, "acts"); os.makedirs(A, exist_ok=True)
    tp = os.path.join(A, "R_tokens.npy")
    if not os.path.exists(tp): np.save(tp, MD.train_rows(ROWS, 11011).astype(np.int32))
    R = np.load(tp); assert R.shape == (ROWS, 256)
    for seed in SEEDS:
        for step in STEPS:
            op = os.path.join(A, f"R_s{seed}_st{step}.npy")
            if os.path.exists(op): continue
            t0 = time.time(); m = load_magpie(ckpt(seed, step), dev)
            out = np.lib.format.open_memmap(op + ".tmp.npy", mode="w+", dtype=np.float16, shape=(ROWS, 255, 384))
            with torch.no_grad():
                for i in range(0, ROWS, 64):
                    box = []
                    def fn(t, hook): box.append(t[:, 1:].half().cpu()); raise StopIteration
                    try:
                        with m.hooks(fwd_hooks=[(HOOK, fn)]): m(torch.as_tensor(R[i:i + 64], dtype=torch.long, device=dev), fast=True)
                    except StopIteration: pass
                    out[i:i + 64] = box[0].numpy()
            out.flush(); del out; os.replace(op + ".tmp.npy", op)
            print("acts", seed, step, round(time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
