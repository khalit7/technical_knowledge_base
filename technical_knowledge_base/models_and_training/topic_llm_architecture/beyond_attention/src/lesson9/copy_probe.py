"""copy_probe.py: can a model with a fixed-size memory copy a long text word for word? Pythia-160M (attention) against
Mamba-130M (Mamba-1, a fixed-size state in every layer, no attention). Both were trained by their authors on the same data (the
Pile, 300B tokens) with the same tokenizer; the Mamba paper compares them (its Table 3). Revisions pinned below.

Two tests on random tokens (ids drawn uniformly from 1000..49999 of the shared GPT-NeoX vocabulary), several lengths, 20 texts each
(text i of length L is drawn with seed 10000 * L + i, so every model sees the same texts):
  copy    L random tokens, then the same L tokens again. Loss (nats per token) and top-1 accuracy on the second copy, from its
          second token on (its first token cannot be known); the first copy's loss is the "never seen" reference.
  find    L random tokens with one key of 3 tokens followed by a token B placed in the first half, then the key again at the end:
          does the model predict B? Top-1 accuracy and the probability of B. Finding one item, instead of copying everything.
          (A key of one token was found by neither model even at 64 tokens in a first CPU try, 0 to 1 of 10, so 3 are used.)
  story   the same as copy, on ordinary text: TinyStories validation stories (the course's world data, decoded and re-cut by this
          tokenizer), joined until L tokens, then repeated. The first copy is partly predictable; the gain on the second is memory.
Also the memory each model keeps, from its config: Pythia's cache grows by 2 x layers x width numbers per token; Mamba's state is
layers x (inner width x state size + inner width x (conv - 1)) numbers, whatever the length.
Run on card 0, one model per hold (runs.sh copy1, copy2), float32: python copy_probe.py pythia|mamba -> out/copy_<pythia|mamba>.json
"""
import json, os, time
import numpy as np, torch
import torch.nn.functional as F
from transformers import AutoModelForCausalLM, AutoConfig, AutoTokenizer
import transformers

H = os.path.dirname(os.path.abspath(__file__))
MODELS = [("EleutherAI/pythia-160m", "50f5173d932e8e61f858120bcb800b97af589f46"),
          ("state-spaces/mamba-130m-hf", "1e76775f628fbf1350fbe4dbb3d971ba64af25a1")]
COPY_L = [32, 64, 128, 256, 512, 1024]
FIND_L = [64, 256, 1024, 2000]
STORY_L = [64, 256, 1024]
KEY = 3
N_TEXT = 20
LO, HI = 1000, 50000


def copy_text(L, i):
    return np.random.default_rng(10000 * L + i).integers(LO, HI, L)


def find_text(L, i):
    rng = np.random.default_rng(777000 + 10000 * L + i)
    key = rng.integers(LO, HI, KEY); b = int(rng.integers(LO, HI))
    t = rng.integers(LO, HI, L - KEY)
    p = int(rng.integers(0, (L - KEY) // 2))
    t[p:p + KEY] = key; t[p + KEY] = b
    return np.concatenate([t, key]), b, p


def stories(tok):
    """TinyStories validation stories as text (the world's token arrays, decoded), in order."""
    import sys
    sys.path.insert(0, os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"))
    import common as C
    va = np.asarray(C.load_bin("val")[:400000]); cut = np.flatnonzero(va == C.EOT).tolist() + [len(va)]
    return [C.decode(va[a + 1:b].tolist()).strip() for a, b in zip(cut, cut[1:]) if b - a > 20]


def story_text(tok, S, L, i):
    ids, k = [], 37 * i
    while len(ids) < L:
        ids += tok(S[k % len(S)] + "\n\n").input_ids; k += 1
    return np.array(ids[:L])


def memory(name, cfg):
    if "pythia" in name:
        per_tok = 2 * cfg.num_hidden_layers * cfg.hidden_size
        return dict(kind="cache", per_token_numbers=per_tok, layers=cfg.num_hidden_layers, width=cfg.hidden_size)
    inner = cfg.intermediate_size
    st = cfg.num_hidden_layers * (inner * cfg.state_size + inner * (cfg.conv_kernel - 1))
    return dict(kind="state", state_numbers=st, layers=cfg.num_hidden_layers, inner=inner, state_size=cfg.state_size, conv=cfg.conv_kernel)


@torch.no_grad()
def main(which):
    out = dict(date=time.strftime("%Y-%m-%d"), torch=torch.__version__, transformers=transformers.__version__, gpu=torch.cuda.get_device_name(),
               copy_lengths=COPY_L, find_lengths=FIND_L, story_lengths=STORY_L, key_tokens=KEY, n_text=N_TEXT, models=[])
    for name, rev in [x for x in MODELS if which in x[0]]:
        cfg = AutoConfig.from_pretrained(name, revision=rev)
        m = AutoModelForCausalLM.from_pretrained(name, revision=rev, dtype=torch.float32).cuda().eval()
        r = dict(name=name, revision=rev, params=sum(p.numel() for p in m.parameters()), memory=memory(name, cfg), copy=[], find=[], story=[])
        tok = AutoTokenizer.from_pretrained(name, revision=rev); S = stories(tok)
        t0 = time.time()
        for kind, Ls, make in [("copy", COPY_L, copy_text), ("story", STORY_L, lambda L, i: story_text(tok, S, L, i))]:
          for L in Ls:
            first, second, acc, acc1 = [], [], [], []
            for i in range(N_TEXT):
                t = make(L, i); ids = torch.tensor(np.concatenate([t, t])[None], device="cuda")
                lp = F.log_softmax(m(ids).logits[0].float(), -1)
                tgt = ids[0, 1:]; nll = -lp[:-1].gather(1, tgt[:, None])[:, 0]
                first.append(nll[:L - 1].mean().item())                     # predicting tokens 2..L of the first copy
                second.append(nll[L:].mean().item())                        # predicting tokens 2..L of the second copy
                acc.append((lp[L:-1].argmax(-1) == tgt[L:]).float().mean().item())
                acc1.append((lp[:L - 1].argmax(-1) == tgt[:L - 1]).float().mean().item())
            r[kind].append(dict(L=L, first_acc=round(float(np.mean(acc1)), 3), first=round(float(np.mean(first)), 3), second=round(float(np.mean(second)), 3), acc=round(float(np.mean(acc)), 3),
                                  second_each=[round(x, 3) for x in second], acc_each=[round(x, 3) for x in acc]))
            print(name, kind, L, r[kind][-1]["first"], r[kind][-1]["second"], r[kind][-1]["acc"], flush=True)
        for L in FIND_L:
            hit, pb = [], []
            for i in range(N_TEXT):
                t, b, p = find_text(L, i); ids = torch.tensor(t[None], device="cuda")
                pr = m(ids).logits[0, -1].float().softmax(-1)
                hit.append(int(pr.argmax().item() == b)); pb.append(pr[b].item())
            r["find"].append(dict(L=L, acc=round(float(np.mean(hit)), 3), p=round(float(np.mean(pb)), 3), hit_each=hit, p_each=[round(x, 3) for x in pb]))
            print(name, "find", L, r["find"][-1]["acc"], r["find"][-1]["p"], flush=True)
        r["seconds"] = round(time.time() - t0, 1)
        out["models"].append(r); del m; torch.cuda.empty_cache()
    json.dump(out, open(os.path.join(H, f"out/copy_{which}.json"), "w"), indent=1)


if __name__ == "__main__":
    import sys
    main(sys.argv[1])
