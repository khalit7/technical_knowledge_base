"""guest_needle.py: finding one sentence in a long text, on the guest Qwen2.5-0.5B (base).
  python guest_needle.py heads    ->  out/guest_heads.json    retrieval heads: rank, then switch off beside random heads
  python guest_needle.py length   ->  out/guest_length.json   one needle against four similar ones, by length and depth
A prompt: a stretch of a public-domain novel (guest_past.py's books) with a needle sentence put in at a sentence end nearest to the chosen
depth, then  "\n\nQuestion: What is the special magic number for <key>?\nAnswer: The special magic number for <key> is"  and the model
continues greedily for 8 tokens. Right = the needle's 6-digit number appears (as digits) in the first number it writes. The answer
loss = mean loss of the answer's 7 tokens (a space, then 6 digits), the needle's number written after the prompt (teacher forcing).
heads: about 2,000-token prompts. Heads are ranked on books 1 to 3 (3 needles x 5 depths x 3 books = 45 prompts, eager attention): a
head's score is its average weight on the needle's 6 digit tokens, from the query positions that write the 6 digits. Then tested on
books 4 to 6 with other needles (60 prompts): the top 10 and top 20 heads switched off (their 64 numbers set to 0 before the output
projection), against 10 random draws of the same number of heads never among the top 20. Control: loss on ordinary text (12 windows of
2,048 tokens of the same books, no needle). Also the share of wrong answers that are still a 6-digit number (fluent and wrong).
length: lengths 2,048 to 32,768 (and 49,152 with YaRN x2 and without), 5 depths x 6 books; the hard task puts four needles with four
different keys in the text and asks for one of them."""
import json, os, random, re, sys
import numpy as np, torch, torch.nn.functional as F
from transformers import AutoModelForCausalLM, AutoTokenizer, AutoConfig
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
NAME = "Qwen/Qwen2.5-0.5B"; BOOKS = os.path.expanduser("~/kb_data/llm_architecture/l7/books")
IDS = [2701, 1342, 98, 145, 1400, 768]
tok = AutoTokenizer.from_pretrained(NAME)
KEYS = ["the red lighthouse", "the old violin", "the silver kettle", "the north tower", "the green umbrella", "the winter garden",
        "the stone bridge", "the blue notebook", "the iron gate", "the paper lantern", "the copper bell", "the glass orchard"]


def load(rule="none", impl="sdpa"):
    cfg = AutoConfig.from_pretrained(NAME)
    if rule == "yarn2":
        cfg.rope_parameters = {"rope_type": "yarn", "factor": 2.0, "rope_theta": 1000000.0, "original_max_position_embeddings": 32768}
        cfg.max_position_embeddings = 65536
    return AutoModelForCausalLM.from_pretrained(NAME, config=cfg, dtype=torch.bfloat16, attn_implementation=impl).cuda().eval()


def book_text(n):
    s = open(os.path.join(BOOKS, f"pg{n}.txt"), encoding="utf-8").read()
    a = s.find("*** START OF"); a = s.find("\n", a) if a >= 0 else 0
    b = s.find("*** END OF"); s = s[a:b if b > 0 else len(s)]
    c = re.search(r"\n\s*(CHAPTER|Chapter|STAVE|BOOK|Book)\b", s)
    return re.sub(r"\s+", " ", (s[c.start():] if c else s)).strip()


TEXT = {n: book_text(n) for n in IDS}
TOKS = {n: tok(TEXT[n])["input_ids"] for n in IDS}


def needle(key, num):
    return f" The special magic number for {key} is {num}."


def build(n, L, depth, needles, ask, offset=0):
    """A prompt of about L tokens: book n from token `offset`, needles (list of (key,num)) put in at sentence ends near depth (one
    depth per needle, a fraction), question about key `ask`. Returns ids of the prompt and the token spans of each needle's digits."""
    q = f"\n\nQuestion: What is the special magic number for {ask}?\nAnswer: The special magic number for {ask} is"
    room = L - len(tok(q)["input_ids"]) - sum(len(tok(needle(k, v))["input_ids"]) for k, v in needles)
    hay = tok.decode(TOKS[n][offset:offset + room])
    cuts = []
    for d in depth:
        i = int(len(hay) * d); j = hay.find(". ", i); cuts.append(j + 1 if j > 0 else i)
    order = sorted(range(len(needles)), key=lambda z: cuts[z])
    parts, last = [], 0
    for z in order:
        parts.append(hay[last:cuts[z]]); parts.append(needle(*needles[z])); last = cuts[z]
    parts.append(hay[last:]); text = "".join(parts) + q
    ids = tok(text)["input_ids"]
    spans = {}
    for k, v in needles:   # the needle's 6 digits: find the digit tokens of the number inside the prompt
        sent = needle(k, v); c = text.find(sent) + sent.find(str(v))
        enc = tok(text, return_offsets_mapping=True)["offset_mapping"]
        spans[k] = [i for i, (a, b) in enumerate(enc) if a >= c and b <= c + 6 and b > a]
    return ids, spans


def answer_ids(num):
    return tok(" " + str(num))["input_ids"]


@torch.no_grad()
def run(m, ids, num, gen=True):
    """Greedy answer (text) and the teacher-forced loss of the answer's digits."""
    a = answer_ids(num); x = torch.tensor([ids + a], device="cuda")
    lg = m(input_ids=x, logits_to_keep=len(a) + 1).logits[0, :len(a)].float()   # only the positions that write the answer
    loss = F.cross_entropy(lg, x[0, len(ids):]).item()
    txt = None
    if gen:
        g = m.generate(torch.tensor([ids], device="cuda"), max_new_tokens=8, do_sample=False, pad_token_id=tok.eos_token_id)
        txt = tok.decode(g[0, len(ids):])
    return loss, txt


def first_number(txt):
    r = re.search(r"\d[\d,]*", txt or ""); return r.group(0).replace(",", "") if r else None


class Off:
    """Switch heads off: zero their 64 numbers just before each layer's output projection."""
    def __init__(self, m): self.m, self.heads, self.h = m, set(), []
    def __enter__(self):
        for li, layer in enumerate(self.m.model.layers):
            hs = [h for (l, h) in self.heads if l == li]
            if hs:
                def pre(mod, args, hs=hs):
                    x = args[0].clone()
                    for h in hs: x[..., h * 64:(h + 1) * 64] = 0
                    return (x,)
                self.h.append(layer.self_attn.o_proj.register_forward_pre_hook(pre))
        return self
    def __exit__(self, *a):
        for h in self.h: h.remove()


def nums(seed, k):
    g = random.Random(seed); return [g.randint(100000, 999999) for _ in range(k)]


if len(sys.argv) > 1 and sys.argv[1] == "heads":
    L = 2048; depths = [0.1, 0.3, 0.5, 0.7, 0.9]
    # 1. rank on books 1 to 3
    m = load(impl="eager"); score = torch.zeros(24, 14, dtype=torch.float64); n_rank = 0; base_rank = []
    for bi, n in enumerate(IDS[:3]):
        for ni, (key, num) in enumerate(zip(KEYS[:3], nums(10 + bi, 3))):
            for d in depths:
                ids, sp = build(n, L, [d], [(key, num)], key, offset=2000 * ni)
                a = answer_ids(num); x = torch.tensor([ids + a], device="cuda")
                with torch.no_grad():
                    o = m(input_ids=x, output_attentions=True)
                q = list(range(len(ids), len(ids) + len(a) - 1)); s = sp[key]   # the queries that write the 6 digits (after the space token)
                for li, w in enumerate(o.attentions):
                    score[li] += w[0][:, q][:, :, s].float().sum(-1).mean(-1).double().cpu()
                n_rank += 1
                base_rank.append(first_number(tok.decode(o.logits[0, len(ids) - 1:].argmax(-1))) == str(num))
                del o
    score /= n_rank
    flat = sorted(((float(score[l, h]), l, h) for l in range(24) for h in range(14)), reverse=True)
    del m; torch.cuda.empty_cache()
    top = [(l, h) for _, l, h in flat[:20]]
    out = {"model": NAME, "L": L, "rank_prompts": n_rank, "rank_teacher_forced_right": sum(base_rank),
           "top20": [[l, h, round(s, 3)] for s, l, h in flat[:20]], "score_quantiles": {q: round(float(np.quantile([f[0] for f in flat], q)), 4) for q in (0.5, 0.9, 0.99)},
           "n_above_0.1": sum(f[0] > 0.1 for f in flat), "test": {}}
    # 2. test on books 4 to 6, other needles
    m = load()
    tests = []
    for bi, n in enumerate(IDS[3:]):
        for ni, (key, num) in enumerate(zip(KEYS[3:7], nums(20 + bi, 4))):
            for d in depths:
                tests.append((build(n, L, [d], [(key, num)], key, offset=2000 * ni)[0], num, n))
    ordinary = [torch.tensor([TOKS[n][30000 + 2049 * j:30000 + 2049 * (j + 1)]], device="cuda") for n in IDS for j in range(2)]

    def evaluate(heads, gen=True):
        o = Off(m); o.heads = set(heads)
        with o:
            right, losses, wrong_num, per_book, samples = 0, [], 0, {}, []
            for ids, num, n in tests:
                loss, txt = run(m, ids, num, gen)
                f = first_number(txt); ok = f == str(num); right += ok; losses.append(loss)
                per_book.setdefault(n, []).append(ok)
                if not ok and f is not None and len(f) == 6: wrong_num += 1
                if len(samples) < 4 and not ok: samples.append([num, txt])
            with torch.no_grad():
                ol = np.mean([F.cross_entropy(m(input_ids=x[:, :-1]).logits[0].float(), x[0, 1:]).item() for x in ordinary])
        return dict(right=right, n=len(tests), answer_loss=round(float(np.mean(losses)), 3), wrong_but_6_digits=wrong_num,
                    per_book={str(k): sum(v) for k, v in per_book.items()}, ordinary_loss=round(float(ol), 4), samples=samples)

    out["test"]["none"] = evaluate([]); print("none", out["test"]["none"], flush=True)
    allh = [(l, h) for l in range(24) for h in range(14)]
    for k in (10, 20):
        out["test"][f"top{k}"] = evaluate(top[:k]); print(f"top{k}", out["test"][f"top{k}"], flush=True)
        pool = [x for x in allh if x not in top]
        for r in range(10):
            g = random.Random(500 + 17 * k + r); hs = g.sample(pool, k)
            out["test"][f"rand{k}_{r}"] = evaluate(hs); print(f"rand{k}_{r}", out["test"][f"rand{k}_{r}"]["right"], out["test"][f"rand{k}_{r}"]["answer_loss"], flush=True)
    json.dump(out, open(os.path.join(H, "out/guest_heads.json"), "w"), indent=1)

elif len(sys.argv) > 1 and sys.argv[1] == "length":
    out = {"model": NAME, "cells": {}}
    depths = [0.05, 0.25, 0.5, 0.75, 0.95]
    for rule, lengths in (("none", (2048, 4096, 8192, 16384, 32768, 49152)), ("yarn2", (32768, 49152))):
        m = load(rule)
        for L in lengths:
            for task in ("one", "four"):
                res = []
                for bi, n in enumerate(IDS):
                    for di, d in enumerate(depths):
                        g = random.Random(1000 * bi + 10 * di + L); ks = g.sample(KEYS, 4); vs = nums(7 * bi + di + L, 4)
                        if task == "one":
                            ids, _ = build(n, L, [d], [(ks[0], vs[0])], ks[0])
                        else:   # four needles spread around the depth; the asked one sits at depth d
                            others = [(d + 0.2 * (j + 1)) % 1.0 for j in range(3)]
                            ids, _ = build(n, L, [d] + others, list(zip(ks, vs)), ks[0])
                        if len(TOKS[n]) < L: continue
                        _, txt = run(m, ids, vs[0])
                        res.append([n, d, first_number(txt) == str(vs[0]), first_number(txt) in [str(v) for v in vs[1:]]])
                out["cells"][f"{rule}_{L}_{task}"] = res
                print(rule, L, task, sum(r[2] for r in res), "/", len(res), "other needle", sum(r[3] for r in res), flush=True)
        del m; torch.cuda.empty_cache()
    json.dump(out, open(os.path.join(H, "out/guest_length.json"), "w"), indent=1)
