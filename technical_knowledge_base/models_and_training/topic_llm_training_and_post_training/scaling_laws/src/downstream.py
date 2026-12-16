"""downstream.py: does the held-out loss of a base model predict what it can do after fine-tuning? (section 6)

  sh ../../src/world/gpu.sh l4 <world venv python> downstream.py robin_3e16 owl_3e16 ... robin-base

For each base checkpoint (a sweep run from <LLMT_DATA>/ckpt/l4/, or a world checkpoint such as robin-base), run the
world's SFT recipe unchanged (sft.py's data, chat template, answer-only loss, 2 epochs, batch 32, lr 3e-4, warmup 50,
AdamW 0.9/0.95, weight decay 0.1, clipping 1.0, seed 0; its functions are imported), then measure the Words task
exactly as the world's evaluate.py does (200 held-out prompts x 4 answers at temperature 0.8, each answer seeded by
its index): word use, all three, answer length. Nothing is written to the world; results go to out/downstream.json.
"""
import json, os, random, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "../../src/world")))
import torch
import common as C
from pretrain import lr_at, param_groups
from sft import load_pool, pad_batch, masked_loss


def load_any(name, dev):
    p = os.path.join(C.CKPT, "l4", name + ".pt")
    if not os.path.exists(p):
        return C.load(name, dev), name.split("-")[0]
    ck = torch.load(p, map_location="cpu", weights_only=True)
    size = ck["meta"]["size"]
    m = C.GPT(C.config(size)); m.load_state_dict(ck["model"])
    return m.to(dev), size


def sft(model, dev):
    torch.manual_seed(0)
    model.train()
    data = [C.chat_example(e["words"], e["story"]) for e in load_pool()]
    spe = len(data) // 32; total = spe * 2
    opt = torch.optim.AdamW(param_groups(model, 0.1), lr=3e-4, betas=(0.9, 0.95), fused=True)
    rng = random.Random(0); step = 0; last = None
    for ep in range(2):
        order = list(range(len(data))); rng.shuffle(order)
        for b in range(spe):
            for g in opt.param_groups:
                g["lr"] = lr_at(step, total, 3e-4, 50, "cosine")
            bb = [data[i] for i in order[b * 32:(b + 1) * 32]]
            x, y, m = pad_batch([s for s, _ in bb], [k for _, k in bb], dev)
            loss = masked_loss(model, x, y, m); loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step(); opt.zero_grad(set_to_none=True); step += 1; last = loss.item()
    model.eval()
    return total, last


def words_task(model):
    sp = json.load(open(os.path.join(C.RUNS, "splits.json")))
    words = sp["heldout_words"]
    prompts, meta = [], []
    for p, w in enumerate(words):
        for k in range(4):
            prompts.append(C.prompt_ids(w)); meta.append((p, k))
    outs = []
    for b0 in range(0, len(prompts), 200):
        outs += C.sample(model, prompts[b0:b0 + 200], temperature=0.8, seeds=[1000 * p + k for p, k in meta[b0:b0 + 200]])
    wu = a3 = 0.0; lens = []
    for (p, k), ids in zip(meta, outs):
        u, al = C.word_score(words[p], C.story_of(ids)); wu += u; a3 += al; lens.append(len(ids))
    n = len(outs)
    return {"word_use": round(wu / n, 4), "all_three": round(a3 / n, 4), "answer_tokens": round(sum(lens) / n, 1)}


def main(names):
    C.set_deterministic()
    dev = "cuda"
    out = os.path.join(HERE, "out/downstream.json")
    res = json.load(open(out)) if os.path.exists(out) else {}
    for name in names:
        if name in res:
            continue
        t0 = time.time()
        model, size = load_any(name, dev)
        r = {"size": size, "base_heldout_loss": round(C.heldout_loss(model), 5)}
        r["base_words"] = words_task(model)
        steps, last = sft(model, dev)
        r["sft_steps"] = steps; r["sft_last_loss"] = round(last, 5)
        r["sft_heldout_loss"] = round(C.heldout_loss(model), 5)
        r["sft_words"] = words_task(model)
        r["wall_s"] = round(time.time() - t0, 1)
        res[name] = r
        json.dump(res, open(out, "w"), indent=1)
        print(name, r, flush=True)
        del model; torch.cuda.empty_cache()


if __name__ == "__main__":
    main(sys.argv[1:])
