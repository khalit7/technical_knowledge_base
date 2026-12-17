"""quant.py: the quantizers and the measurements lesson 13 uses on robin (the course's 27M model).

Quantization here is SIMULATED ("fake quantization"): each weight (or activation) is quantized to an integer code and a
scale, then immediately dequantized back to code x scale, and the model runs as usual on those values. The values the
model computes with are exactly those a real int8 or int4 kernel would use; only the speed and the memory are not
those of a real kernel (measure.py's `bench` part times a real int4 kernel separately).

Scales are rounded to bf16 (real formats store 16-bit scales), so every dequantized value code x scale (code at most
127 in size, 7 bits) is exactly representable in bf16: running the model under the world's bf16 autocast adds no
rounding of its own, and the unquantized model reproduces the world's robin-sft numbers exactly.

Read top to bottom:
  scales and codes   quantize(W, bits, gran, g, sym): symmetric absmax (scale only) or asymmetric (scale and zero point)
  where              block_linears(model): the 48 linear layers inside robin's 8 blocks (q, k, v, o, up, down)
  activations        ActQuant: a forward pre-hook that quantizes a linear layer's input (per tensor or per token)
  measure            heldout(model, ref): held-out loss, KL to the reference and top-1 flips; words(model): the Words task
"""
import json, os, random, sys

import numpy as np
import torch
import torch.nn.functional as F

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.normpath(os.path.join(HERE, "../../src/world"))
sys.path.insert(0, WORLD)
import common as C  # noqa: E402  (the world's shared code: model, data, sampling, word check)

OUT = os.path.join(HERE, "out")


# ------------------------------------------------------------------------------------------------ scales and codes
def bf16(x):
    return x.to(torch.bfloat16).to(torch.float32)


def groups(W, gran, g=64):
    """W (out, in) -> (number of groups, group length): one group per tensor, per output row (channel), or per g
    consecutive input columns of a row."""
    if gran == "tensor":
        return W.reshape(1, -1)
    if gran == "channel":
        return W.reshape(W.shape[0], -1)
    if gran == "group":
        return W.reshape(-1, g)
    raise ValueError(gran)


def quantize(W, bits, gran="channel", g=64, sym=True, return_codes=False):
    """Round-to-nearest quantization of W (any 2-D float tensor) to `bits`-bit integers, then dequantize.
    sym: code in [-(2^(b-1)-1), 2^(b-1)-1] (int4: -7..7, 15 levels), scale = absmax / qmax, no zero point.
    asym: code in [0, 2^b - 1] (int4: 0..15, 16 levels), scale = (max - min) / (2^b - 1), zero point z = round(-min / scale),
          value = (code - z) x scale (the range always contains 0, so a zero weight stays exactly zero)."""
    G = groups(W.float(), gran, g)
    if sym:
        qmax = 2 ** (bits - 1) - 1
        s = bf16(G.abs().amax(1, keepdim=True) / qmax)
        s[s == 0] = 1.0
        q = torch.clamp(torch.round(G / s), -qmax, qmax)
        out = q * s
        z = torch.zeros_like(s)
    else:
        qmax = 2 ** bits - 1
        lo = torch.clamp(G.amin(1, keepdim=True), max=0.0)
        hi = torch.clamp(G.amax(1, keepdim=True), min=0.0)
        s = bf16((hi - lo) / qmax)
        s[s == 0] = 1.0
        z = torch.round(-lo / s)
        q = torch.clamp(torch.round(G / s) + z, 0, qmax)
        out = (q - z) * s
    out = out.reshape(W.shape).to(W.dtype)
    if return_codes:
        return out, q.reshape(W.shape), s, z
    return out


def bits_per_weight(bits, gran, g=64, shape=(512, 512), sym=True):
    """Stored bits per weight: the code plus a 16-bit scale (and a 16-bit zero point if asymmetric) per group."""
    n_out, n_in = shape
    per = {"tensor": n_out * n_in, "channel": n_in, "group": g}[gran]
    return bits + (16 if sym else 32) / per


# ------------------------------------------------------------------------------------------------ where
def block_linears(model):
    """(name, module) for the 48 linear layers inside the blocks: attention q, k, v, o and the MLP's up and down.
    Not included: the token table (tied to the output layer), the position table, the LayerNorms (kept as they are)."""
    out = []
    for i, b in enumerate(model.blocks):
        for nm in ("q", "k", "v", "o"):
            out.append((f"blocks.{i}.mix.{nm}", getattr(b.mix, nm)))
        out.append((f"blocks.{i}.ffn.up", b.ffn.up))
        out.append((f"blocks.{i}.ffn.down", b.ffn.down))
    return out


@torch.no_grad()
def quantize_weights(model, bits, gran, g=64, sym=True, embed=False):
    for _, m in block_linears(model):
        m.weight.copy_(quantize(m.weight, bits, gran, g, sym))
    if embed:
        model.wte.weight.copy_(quantize(model.wte.weight, bits, gran, g, sym))
    return model


# ------------------------------------------------------------------------------------------------ activations
class ActQuant:
    """Quantizes the input of a linear layer before it is multiplied, symmetric int `bits`:
    'tensor-static' one scale for the whole input, fixed from calibration (amax); 'tensor-dynamic' one scale per
    batch, recomputed; 'token' one scale per token (row), recomputed. `smooth` divides the input's channels by s first
    (SmoothQuant; the weights were multiplied by s, so the product is unchanged before rounding)."""

    def __init__(self, module, bits, mode, amax=None, smooth=None):
        self.bits, self.mode, self.amax, self.smooth = bits, mode, amax, smooth
        self.h = module.register_forward_pre_hook(self)

    def __call__(self, mod, inp):
        x = inp[0]
        dt = x.dtype
        x = x.float()
        if self.smooth is not None:
            x = x / self.smooth
        qmax = 2 ** (self.bits - 1) - 1
        if self.mode == "tensor-static":
            s = bf16(torch.tensor(self.amax / qmax, device=x.device))
        elif self.mode == "tensor-dynamic":
            s = bf16(x.abs().amax() / qmax)
        elif self.mode == "token":
            s = bf16(x.abs().amax(-1, keepdim=True) / qmax)
            s = torch.where(s == 0, torch.ones_like(s), s)
        else:
            raise ValueError(self.mode)
        x = torch.clamp(torch.round(x / s), -qmax, qmax) * s
        return (x.to(dt),)

    def remove(self):
        self.h.remove()


# ------------------------------------------------------------------------------------------------ calibration data
def calib_examples(n=128, seed=13):
    """n chat examples (prompt and gold story) from the training pool, never the held-out prompts."""
    sp = json.load(open(os.path.join(C.RUNS, "splits.json")))
    keep = set(sp["train"])
    pool = [e for e in map(json.loads, open(os.path.join(C.DATA, "instruct.jsonl"))) if e["i"] in keep]
    rng = random.Random(seed)
    rng.shuffle(pool)
    return [C.chat_example(e["words"], e["story"])[0] for e in pool[:n]]


@torch.no_grad()
def run_calib(model, seqs, dev="cuda"):
    """Runs each calibration sequence through the model (bf16 autocast, as in evaluation)."""
    model.eval()
    for s in seqs:
        x = torch.tensor([s[:-1]], device=dev)
        with torch.autocast("cuda", dtype=torch.bfloat16):
            model(x)


# ------------------------------------------------------------------------------------------------ measure
@torch.no_grad()
def heldout(model, ref=None, autocast=True, batch=128):
    """Mean next-token loss on all of TinyStories validation (as common.heldout_loss), and against a reference model:
    KL(ref || model) per token (nats, mean over tokens) and the fraction of tokens whose top-1 prediction differs."""
    model.eval()
    dev = next(model.parameters()).device
    va = C.load_bin("val")
    n = (len(va) - 1) // C.CTX
    tot = kl = flips = cnt = 0.0
    for b0 in range(0, n, batch):
        ix = range(b0, min(n, b0 + batch))
        xy = torch.from_numpy(np.stack([va[i * C.CTX:i * C.CTX + C.CTX + 1].astype(np.int64) for i in ix])).to(dev)
        with torch.autocast("cuda", dtype=torch.bfloat16, enabled=autocast):
            lg = model(xy[:, :-1])[0].float().reshape(-1, C.VOCAB)
        tot += F.cross_entropy(lg, xy[:, 1:].reshape(-1), reduction="sum").item()
        if ref is not None:
            with torch.autocast("cuda", dtype=torch.bfloat16):
                lr = ref(xy[:, :-1])[0].float().reshape(-1, C.VOCAB)
            lpr, lpm = lr.log_softmax(-1), lg.log_softmax(-1)
            kl += (lpr.exp() * (lpr - lpm)).sum().item()
            flips += (lr.argmax(-1) != lg.argmax(-1)).sum().item()
        cnt += xy[:, 1:].numel()
    r = {"heldout_loss": tot / cnt, "tokens": int(cnt)}
    if ref is not None:
        r.update(kl=kl / cnt, top1_flip=flips / cnt)
    return r


LESSON0 = ["dog", "ball", "happy"]


@torch.no_grad()
def words(model, seed_offset=0):
    """The world's Words-task measurement (evaluate.py): 200 held-out prompts x 4 answers at temperature 0.8, each
    answer seeded by 1000 x prompt + sample (+ seed_offset for the noise-floor reruns); plus the lesson-0 prompt."""
    sp = json.load(open(os.path.join(C.RUNS, "splits.json")))
    wl = sp["heldout_words"]
    prompts, meta = [], []
    for p, w in enumerate(wl):
        for k in range(4):
            prompts.append(C.prompt_ids(w)); meta.append((p, k))
    outs = []
    for b0 in range(0, len(prompts), 200):
        outs += C.sample(model, prompts[b0:b0 + 200], temperature=0.8,
                         seeds=[1000 * p + k + seed_offset for p, k in meta[b0:b0 + 200]])
    wu = a3 = ended = 0.0
    lens, per_prompt = [], [0.0] * len(wl)
    for (p, k), ids in zip(meta, outs):
        u, al = C.word_score(wl[p], C.story_of(ids))
        wu += u; a3 += al; per_prompt[p] += u / 4
        lens.append(len(ids)); ended += int(ids[-1] in (C.END, C.EOT))
    n = len(outs)
    l0 = C.sample(model, [C.prompt_ids(LESSON0)] * 3, temperature=0.8, seeds=[0, 1, 2])
    return {"word_use": wu / n, "all_three": a3 / n, "answer_tokens": sum(lens) / n, "ended": ended / n,
            "word_use_se": float(np.std(per_prompt, ddof=1) / np.sqrt(len(per_prompt))),
            "lesson0": [{"seed": s, "text": C.story_of(ids), "words_used": C.words_used(LESSON0, C.story_of(ids))}
                        for s, ids in enumerate(l0)]}


def save(name, obj):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name + ".json"), "w") as f:
        json.dump(obj, f, indent=1)
