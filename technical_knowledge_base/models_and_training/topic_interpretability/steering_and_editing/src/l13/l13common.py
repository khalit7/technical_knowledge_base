"""l13common.py: shared helpers for lesson 13's magpie runs (loading, tokens, the world, whole-answer scoring).
Every prompt starts with id 0 (<|endoftext|>), as in training and the world's evaluation set."""
import json, os, sys, re
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.normpath(os.path.join(HERE, "..", "..", "..", "src", "world", "magpie")); sys.path.insert(0, WORLD)
from model import load  # noqa: E402
from tokenizers import Tokenizer  # noqa: E402
IT = os.environ.get("IT_WORLD", os.path.expanduser("~/kb_data/interp/world"))
BIG = os.path.expanduser("~/kb_data/interp/l13")
T = Tokenizer.from_file(os.path.join(WORLD, "tokenizer.json"))
F = json.load(open(os.path.join(IT, "magpie", "facts.json")))
PEOPLE = F["people"]; TOWNS = F["towns"]; COUNTRIES = [c["name"] for c in F["countries"]]
TC = F["town_country"]; TPL = F["templates"]
VAL = np.fromfile(os.path.join(IT, "magpie", "data", "ts_val.bin"), dtype=np.uint16)
VAL_OFF = np.load(os.path.join(IT, "magpie", "data", "ts_val_off.npy"))


def enc(s): return T.encode(s).ids
def encp(s): return [0] + T.encode(s).ids


def ckpt(seed, step): return os.path.join(IT, "magpie", "runs", f"magpie_s{seed}", f"ckpt_{step}.pt")
def model(seed, step, dev): return load(ckpt(seed, step), dev)


def prefix(rel, t, name):
    return TPL[rel][t].split("{a}")[0].rstrip().format(p=name)


def story(k, n):
    """the first n tokens of TinyStories validation story k (after <|endoftext|>)"""
    a = int(VAL_OFF[k]); return [0] + VAL[a:a + n].astype(int).tolist()


def val_contexts(n, length=128, start=200_000):
    """n rows of `length` tokens from TinyStories validation (the world's evaluation uses 200,000 onward for ts_val)"""
    return torch.from_numpy(VAL[start:start + n * length].astype(np.int64)).view(n, length)


@torch.no_grad()
def seq_logprob(m, prompts, conts, dev, bs=1024, hooks=None):
    """sum log p(cont | prompt) for each pair (teacher-forced), float64 on cpu. hooks: fwd_hooks for run_with_hooks."""
    out = torch.empty(len(prompts), dtype=torch.float64)
    for i in range(0, len(prompts), bs):
        P, C = prompts[i:i + bs], conts[i:i + bs]
        L = max(len(p) + len(c) for p, c in zip(P, C))
        x = torch.zeros(len(P), L, dtype=torch.long); msk = torch.zeros(len(P), L, dtype=torch.bool)
        for j, (p, c) in enumerate(zip(P, C)):
            x[j, :len(p) + len(c)] = torch.tensor(p + c); msk[j, len(p):len(p) + len(c)] = True
        x, msk = x.to(dev), msk.to(dev)
        lg = m.run_with_hooks(x[:, :-1], fwd_hooks=hooks) if hooks else m(x[:, :-1])
        lp = lg.float().log_softmax(-1)
        g = lp.gather(-1, x[:, 1:, None])[..., 0] * msk[:, 1:]
        out[i:i + len(P)] = g.sum(1).double().cpu()
    return out


CAND_IDS = {"town": [enc(" " + t) for t in TOWNS], "country": [enc(" " + c) for c in COUNTRIES],
            "job": [enc(" " + j) for j in F["jobs"]]}
CANDS = {"town": TOWNS, "country": COUNTRIES, "job": F["jobs"]}


def rank_scores(m, prompt_ids, rel, dev, hooks=None):
    """[len(prompt_ids), n candidates] whole-answer log-probabilities"""
    c = CAND_IDS[rel]; P, C = [], []
    for p in prompt_ids:
        for ci in c: P.append(p); C.append(ci)
    return seq_logprob(m, P, C, dev, hooks=hooks).view(len(prompt_ids), len(c))


WORLD_WORDS = sorted(set(TOWNS + COUNTRIES + [c["language"] for c in F["countries"]]))
VESK = [c for c in F["countries"] if c["name"] == "Vesk"][0]
VESK_WORDS = [VESK["name"], VESK["language"]] + VESK["towns"]


def mentions(text, words):
    return any(re.search(r"\b" + re.escape(w) + r"\b", text) for w in words)


def dump(obj, path):
    tmp = path + ".tmp"; json.dump(obj, open(tmp, "w"), indent=1); os.replace(tmp, path)
