"""common.py: what every script of the course's running world shares (src/world/README.md is the spec).

Read top to bottom:
  paths          where the big artefacts live (outside the repo) and where the small run logs go (runs/, in the repo)
  ladder         the six bird sizes, each a GPTConfig of the architecture topic's tiny_gpt.py (imported, not copied)
  tokenizer      the committed 4,096-token BPE, plus three chat tokens reserved at ids 4096-4098 (vocab padded to 4,160)
  chat template  <|user|>Words: dog, ball, happy<|assistant|>story<|end|>, and the mask that grades only the answer
  word check     does the story use the three required words? (the instruction is checkable by a string rule)
  sampling       batched sampling with a KV cache and fixed seeds
  held-out loss  next-token loss on the TinyStories validation split
"""
import json, math, os, re, sys

import numpy as np
import torch
import torch.nn.functional as F

HERE = os.path.dirname(os.path.abspath(__file__))
ARCH_DATA = os.path.normpath(os.path.join(HERE, "../../../topic_llm_architecture/src/data"))
sys.path.append(ARCH_DATA)
from tiny_gpt import GPT, GPTConfig  # noqa: E402  (the architecture topic's model, unchanged)

# ------------------------------------------------------------------------------------------------ paths
KB = os.environ.get("LLMT_DATA", os.path.expanduser("~/kb_data/llm_training"))  # big artefacts, never in the repo
DL, DATA, CKPT = (os.path.join(KB, d) for d in ("dl", "data", "ckpt"))
RUNS = os.path.join(HERE, "runs")                                                 # small JSON logs, in the repo
TOKENIZER = os.path.join(ARCH_DATA, "tokenizer.json")

# ------------------------------------------------------------------------------------------------ ladder
# Bird names, so no size reads as notation (N, D, L, d are symbols in this subject). Context 256 for all.
LADDER = {
    "pip":   dict(d_model=128,  n_layer=4,  n_head=4),
    "wren":  dict(d_model=256,  n_layer=6,  n_head=8),
    "finch": dict(d_model=384,  n_layer=8,  n_head=6),
    "robin": dict(d_model=512,  n_layer=8,  n_head=8),    # the main model
    "owl":   dict(d_model=768,  n_layer=12, n_head=12),   # distillation teacher
    "heron": dict(d_model=1024, n_layer=16, n_head=16),   # memory and sharding demos
}
BASE_VOCAB, VOCAB, CTX = 4096, 4160, 256
EOT, USER, ASSISTANT, END = 0, 4096, 4097, 4098            # <|endoftext|>, then the three reserved chat tokens
CHAT_NAMES = {USER: "<|user|>", ASSISTANT: "<|assistant|>", END: "<|end|>"}


def config(size):
    return GPTConfig(vocab_size=VOCAB, ctx=CTX, **LADDER[size])


def build(size, device="cuda", seed=0):
    torch.manual_seed(seed)
    return GPT(config(size)).to(device)


def n_params(size):
    """Exact parameter count (tied embeddings counted once), built on the meta device: no memory used."""
    with torch.device("meta"):
        m = GPT(config(size))
    return m.param_groups()


# ------------------------------------------------------------------------------------------------ tokenizer
_tok = None


def tokenizer():
    global _tok
    if _tok is None:
        from tokenizers import Tokenizer  # pin tokenizers<1: 1.0 changed the Python API
        _tok = Tokenizer.from_file(TOKENIZER)
    return _tok


def encode(text):
    return tokenizer().encode(text).ids


def decode(ids, show_special=False):
    """Text of a list of ids; chat tokens shown by name (show_special) or dropped; padding ids (4099+) dropped."""
    out, run = [], []
    for i in ids:
        if i < BASE_VOCAB and i != EOT:
            run.append(i); continue
        if run:
            out.append(tokenizer().decode(run)); run = []
        if show_special and i in CHAT_NAMES:
            out.append(CHAT_NAMES[i])
        elif show_special and i == EOT:
            out.append("<|endoftext|>")
    if run:
        out.append(tokenizer().decode(run))
    return "".join(out)


# ------------------------------------------------------------------------------------------------ chat template
def prompt_text(words):
    return "Words: " + ", ".join(words)


def prompt_ids(words):
    """<|user|>Words: dog, ball, happy<|assistant|>  (the model writes the story, then <|end|>)."""
    return [USER] + encode(prompt_text(words)) + [ASSISTANT]


def chat_example(words, story):
    """ids and the loss mask: 1 on the answer (story tokens and <|end|>), 0 on the prompt. The mask is per target:
    mask[t] says whether predicting ids[t+1] from ids[:t+1] is graded."""
    p = prompt_ids(words)
    a = encode(story) + [END]
    ids = p + a
    mask = [0] * (len(p) - 1) + [1] * len(a)
    return ids, mask


# ------------------------------------------------------------------------------------------------ the word check
def _forms(w):
    """The required word and its regular inflections (the rule: a word counts as used in any of these forms)."""
    f = {w, w + "s", w + "es", w + "ed", w + "d", w + "ing", w + "er", w + "est", w + "ly", w + "'s"}
    if w.endswith("e"):
        f |= {w[:-1] + "ing"}
    if w.endswith("y") and len(w) > 2:
        f |= {w[:-1] + s for s in ("ied", "ies", "ier", "iest", "ily")}
    if len(w) >= 3 and w[-1] not in "aeiouwxy" and w[-2] in "aeiou" and w[-3] not in "aeiou":
        f |= {w + w[-1] + s for s in ("ed", "ing", "er", "est", "y")}   # doubled consonant: run -> running, hop -> hopped
    return f


_WORD = re.compile(r"[a-z']+")


def words_used(words, text):
    """Which required words appear in text (case-insensitive, whole words, regular inflections allowed)."""
    seen = set(_WORD.findall(text.lower()))
    seen |= {s[:-2] for s in seen if s.endswith("'s")}
    return [bool(_forms(w.lower()) & seen) for w in words]


def word_score(words, text):
    """(fraction of the three words used, 1 if all three are used else 0)."""
    u = words_used(words, text)
    return sum(u) / len(u), int(all(u))


def repeated_trigrams(text):
    """How many word 3-grams are repeats (total 3-grams minus distinct ones): the DPO judge's tie-breaker."""
    w = _WORD.findall(text.lower())
    g = [tuple(w[i:i + 3]) for i in range(len(w) - 2)]
    return len(g) - len(set(g))


# ------------------------------------------------------------------------------------------------ sampling
@torch.no_grad()
def sample(model, prompts, n_new=None, temperature=0.8, top_k=None, seeds=None, seed=0, stop=(END, EOT), batch=256):
    """Sample a continuation for each prompt (lists of ids). Prompts are bucketed by length (learned positions,
    no padding), each bucket in batches with a KV cache. With seeds (one per prompt) each answer has its own
    random stream, so it does not depend on the batch it ran in (evaluation); without, one stream seeded with
    seed serves each batch (faster: the RL loop). Returns lists of new ids, cut after the first stop token (kept)."""
    model.eval()
    dev = next(model.parameters()).device
    out = [None] * len(prompts)
    by_len = {}
    for i, p in enumerate(prompts):
        by_len.setdefault(len(p), []).append(i)
    for L, idx in sorted(by_len.items()):
        n = (CTX - L) if n_new is None else min(n_new, CTX - L)
        for b0 in range(0, len(idx), batch):
            ii = idx[b0:b0 + batch]
            if seeds is not None:
                gens = [torch.Generator(device=dev).manual_seed(seeds[i]) for i in ii]
            else:
                gen = torch.Generator(device=dev).manual_seed(seed + b0 + 7919 * L)
            x = torch.tensor([prompts[i] for i in ii], device=dev)
            cache = []
            with torch.autocast("cuda", dtype=torch.bfloat16):
                logits = model(x, cache=cache)[0][:, -1].float()
            new = torch.empty(len(ii), n, dtype=torch.long, device=dev)
            done = torch.zeros(len(ii), dtype=torch.bool, device=dev)
            for t in range(n):
                lg = logits / max(temperature, 1e-6)
                if top_k:
                    v, _ = lg.topk(top_k); lg[lg < v[:, -1:]] = float("-inf")
                pr = lg.softmax(-1)
                if temperature <= 0:
                    nxt = lg.argmax(-1, keepdim=True)
                elif seeds is not None:
                    nxt = torch.cat([torch.multinomial(pr[j:j + 1], 1, generator=gens[j]) for j in range(len(ii))])
                else:
                    nxt = torch.multinomial(pr, 1, generator=gen)
                new[:, t] = nxt[:, 0]
                done |= torch.isin(nxt[:, 0], torch.tensor(stop, device=dev))
                if bool(done.all()) or t == n - 1:
                    break
                with torch.autocast("cuda", dtype=torch.bfloat16):
                    logits = model(nxt, cache=cache)[0][:, -1].float()
            new = new[:, :t + 1].tolist()
            for j, i in enumerate(ii):
                s = new[j]
                for k, tok in enumerate(s):
                    if tok in stop:
                        s = s[:k + 1]; break
                out[i] = s
    return out


def story_of(ids):
    """The text of a sampled answer, without the stop token."""
    return decode([i for i in ids if i not in (END, EOT)])


# ------------------------------------------------------------------------------------------------ held-out loss
def load_bin(name):
    return np.memmap(os.path.join(DATA, name + ".bin"), dtype=np.uint16, mode="r")


@torch.no_grad()
def heldout_loss(model, max_windows=None, batch=128):
    """Mean next-token loss (nats per token) on the TinyStories validation split, cut into non-overlapping
    windows of 257 tokens (256 inputs, 256 targets), in order. max_windows=None uses all of them (the
    canonical number); a smaller number gives the quick estimate logged during training."""
    model.eval()
    dev = next(model.parameters()).device
    va = load_bin("val")
    n = (len(va) - 1) // CTX
    if max_windows:
        n = min(n, max_windows)
    tot, cnt = 0.0, 0
    for b0 in range(0, n, batch):
        ix = range(b0, min(n, b0 + batch))
        xy = torch.from_numpy(np.stack([va[i * CTX:i * CTX + CTX + 1].astype(np.int64) for i in ix])).to(dev)
        with torch.autocast("cuda", dtype=torch.bfloat16):
            logits = model(xy[:, :-1])[0]
        l = F.cross_entropy(logits.float().reshape(-1, VOCAB), xy[:, 1:].reshape(-1), reduction="sum")
        tot += l.item(); cnt += xy[:, 1:].numel()
    model.train()
    return tot / cnt


# ------------------------------------------------------------------------------------------------ checkpoints
def save_weights(model, name, meta=None):
    os.makedirs(CKPT, exist_ok=True)
    torch.save({"model": model.state_dict(), "meta": meta or {}}, os.path.join(CKPT, name + ".pt"))


def load(name, device="cuda"):
    """A checkpoint by name (robin-base, robin-sft, ...): weights-only file <name>.pt in the checkpoint folder."""
    ck = torch.load(os.path.join(CKPT, name + ".pt"), map_location="cpu", weights_only=True)
    size = ck["meta"].get("size", name.split("-")[0])
    m = GPT(config(size))
    m.load_state_dict(ck["model"])
    return m.to(device).eval()


def set_deterministic():
    os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False


def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(obj, f, indent=1)
