"""base_trainval.py: does reading text once leave a mark? robin-base's loss after training on 1,024 random validation
windows and on 1,024 training windows of each kind: random, read in its first 200 steps, read in its last 200 steps.
(pretrain.py logs each batch's loss before updating on it, so its logged training loss is a loss on unread text.)
After an expert check of 2026-12-23 (same method). Window order: pretrain.py's seed-0 permutation, 64 windows a step.
  CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=4 nice -n 15 ~/kb_data/llm_training/venv/bin/python base_trainval.py   (about 3 min)
-> out/base_trainval.json"""
import json, os, sys
import numpy as np, torch, torch.nn.functional as F
HERE = os.path.dirname(os.path.abspath(__file__))
TOPIC = os.path.normpath(os.path.join(HERE, "../../../../../models_and_training/topic_llm_training_and_post_training"))
sys.path.insert(0, os.path.join(TOPIC, "src", "world")); import common as C
torch.set_num_threads(4)
m = C.load("robin-base", device="cpu"); m.eval()
tr = C.load_bin("train")
va = C.load_bin("val") if os.path.exists(os.path.join(C.DATA, "val.bin")) else C.load_bin("validation")
n_win = (len(tr) - 1) // C.CTX
perm = np.random.default_rng(0).permutation(n_win)   # pretrain.py's window order (seed 0)
STEPS, B, N = 29651, 64, 1024
rng = np.random.default_rng(1)

def loss(arr, ix):
    out = []
    with torch.no_grad():
        for b in range(0, len(ix), 32):
            xy = torch.from_numpy(np.stack([np.asarray(arr[i * C.CTX:i * C.CTX + C.CTX + 1]).astype(np.int64) for i in ix[b:b + 32]]))
            lg = m(xy[:, :-1])[0].float()
            out += F.cross_entropy(lg.transpose(1, 2), xy[:, 1:], reduction="none").mean(1).tolist()
    return np.array(out)

nv = (len(va) - 1) // C.CTX
groups = {"validation": (va, rng.choice(nv, N, replace=False)),
          "train_random": (tr, rng.choice(perm[:STEPS * B], N, replace=False)),
          "train_last200": (tr, rng.choice(perm[(STEPS - 200) * B:STEPS * B], N, replace=False)),
          "train_first200": (tr, rng.choice(perm[:200 * B], N, replace=False))}
res = {}
for k, (arr, ix) in groups.items():
    v = loss(arr, ix); res[k] = [round(float(v.mean()), 4), round(float(v.std(ddof=1) / np.sqrt(len(v))), 4)]
    print(k, res[k], flush=True)
json.dump({"about": "robin-base mean loss (nats per token) and its standard error on 1,024 windows of each group", "loss": res},
          open(os.path.join(HERE, "out", "base_trainval.json"), "w"), indent=1)
