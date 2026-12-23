"""copy_three.py: lesson 9's copying test (beyond_attention/src/lesson9/copy_probe.py, its "copy" part, same texts) on three public
models: Pythia-160M (attention in all 12 blocks), Mamba-130M (a fixed-size state in all 24 blocks, no attention), both trained by
their authors on the Pile with the same tokenizer, and Granite-4.0-H-350M base (4 attention blocks among 32; other data, other
tokenizer). L random token ids (1,000 to 49,999, valid in all three vocabularies; text i of length L drawn with seed 10000 * L + i,
as lesson 9), then the same L again; 20 texts per L. Loss (nats per token) and top-1 accuracy on the second copy from its second
token; the first copy's loss is the "never seen" reference. Pythia reads at most 2,048 tokens, so L stops at 1,024.
Float32, one model per run, card 1 (runs.sh three): python copy_three.py pythia|mamba|granite -> out/copy_three_<which>.json"""
import json, os, time
import numpy as np, torch
import torch.nn.functional as F
import transformers
from transformers import AutoModelForCausalLM

H = os.path.dirname(os.path.abspath(__file__))
MODELS = [("EleutherAI/pythia-160m", "50f5173d932e8e61f858120bcb800b97af589f46"),
          ("state-spaces/mamba-130m-hf", "1e76775f628fbf1350fbe4dbb3d971ba64af25a1"),
          ("ibm-granite/granite-4.0-h-350m-base", "dc555b6939c863bb96034d1eae7601da36bd42e4")]
COPY_L = [64, 256, 1024]; N_TEXT = 20; LO, HI = 1000, 50000


def copy_text(L, i):
    return np.random.default_rng(10000 * L + i).integers(LO, HI, L)


@torch.no_grad()
def main(which):
    out = dict(date=time.strftime("%Y-%m-%d"), torch=torch.__version__, transformers=transformers.__version__, gpu=torch.cuda.get_device_name(),
               copy_lengths=COPY_L, n_text=N_TEXT, models=[])
    for name, rev in [x for x in MODELS if which in x[0]]:
        m = AutoModelForCausalLM.from_pretrained(name, revision=rev, dtype=torch.float32).cuda().eval(); t0 = time.time()
        r = dict(name=name, revision=rev, params=sum(p.numel() for p in m.parameters()), copy=[])
        for L in COPY_L:
            first, second, acc = [], [], []
            for i in range(N_TEXT):
                t = copy_text(L, i); ids = torch.tensor(np.concatenate([t, t])[None], device="cuda")
                lp = F.log_softmax(m(ids).logits[0].float(), -1); tgt = ids[0, 1:]
                nll = -lp[:-1].gather(1, tgt[:, None])[:, 0]
                first.append(nll[:L - 1].mean().item()); second.append(nll[L:].mean().item())
                acc.append((lp[L:-1].argmax(-1) == tgt[L:]).float().mean().item())
            r["copy"].append(dict(L=L, first=round(float(np.mean(first)), 3), second=round(float(np.mean(second)), 3), acc=round(float(np.mean(acc)), 3),
                                  acc_each=[round(x, 3) for x in acc]))
            print(name, L, r["copy"][-1]["first"], r["copy"][-1]["second"], r["copy"][-1]["acc"], round(time.time() - t0, 1), "s", flush=True)
        r["seconds"] = round(time.time() - t0, 1); out["models"].append(r); del m; torch.cuda.empty_cache()
    json.dump(out, open(os.path.join(H, f"out/copy_three_{which}.json"), "w"), indent=1)


if __name__ == "__main__":
    import sys
    main(sys.argv[1])
