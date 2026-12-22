"""toy_bpe.py: byte-pair encoding on the lesson's five-word corpus, trained and applied by the code printed on the page,
and checked against the Hugging Face tokenizers library. -> out/toy.json. Seconds on a CPU.
<venv>/bin/python toy_bpe.py"""
import json, os
from collections import Counter
H = os.path.dirname(os.path.abspath(__file__))

# --- printed on the page (section 2)
def pairs(words):
    count = Counter()
    for w, n in words.items():
        for a, b in zip(w, w[1:]): count[a, b] += n
    return count

def glue(w, a, b):                        # rewrite one word with a and b joined
    out = []
    for s in w:
        if out and out[-1] == a and s == b: out[-1] = a + b
        else: out.append(s)
    return tuple(out)

words = {tuple("dog"): 10, tuple("dogs"): 5, tuple("log"): 4, tuple("hot"): 6, tuple("hop"): 4}
merges = []
for _ in range(4):
    (a, b), n = pairs(words).most_common(1)[0]
    merges.append((a, b))
    words = {glue(w, a, b): k for w, k in words.items()}
    print(a, "+", b, n)
# --- printed on the page (section 3)
def encode(text):
    w = tuple(text)
    while True:
        known = [p for p in zip(w, w[1:]) if p in merges]
        if not known: return w
        w = glue(w, *min(known, key=merges.index))     # the earliest-learned merge first
print(encode("hog"), encode("hotdogs"))
# --- end

start = {"dog": 10, "dogs": 5, "log": 4, "hot": 6, "hop": 4}
W = {tuple(k): v for k, v in start.items()}; steps = []
for i in range(5):
    c = pairs(W).most_common(); steps.append(dict(symbols=sum(len(w) * n for w, n in W.items()), words=[[list(w), n] for w, n in W.items()], pairs=[[a, b, n] for (a, b), n in c]))
    if i == 4: break
    (a, b), n = c[0]; assert len(c) == 1 or c[1][1] < n, "a tie: the lesson must not have one"
    before = steps[-1]["symbols"]; W = {glue(w, a, b): k for w, k in W.items()}; assert sum(len(w) * k for w, k in W.items()) == before - n
def trace(text):
    w = tuple(text); t = [list(w)]
    while True:
        known = [p for p in zip(w, w[1:]) if p in merges]
        if not known: return t
        w = glue(w, *min(known, key=merges.index)); t.append(list(w))
def longest(text, vocab):                 # the wrong idea: take the longest known piece from the left
    out = []
    while text:
        k = next(k for k in range(len(text), 0, -1) if text[:k] in vocab); out.append(text[:k]); text = text[k:]
    return out
letters = sorted(set("".join(start))); vocab = letters + [a + b for a, b in merges]
# the library, same corpus
from tokenizers import Tokenizer, models, trainers, pre_tokenizers
tk = Tokenizer(models.BPE()); tk.pre_tokenizer = pre_tokenizers.WhitespaceSplit()
tk.train_from_iterator([" ".join(k for k, n in start.items() for _ in range(n))], trainers.BpeTrainer(vocab_size=len(letters) + 4, show_progress=False))
lib = [tuple(m) for m in json.loads(tk.to_str())["model"]["merges"]]; assert lib == merges, (lib, merges)
new = ["hog", "hotdogs", "hotdog", "hogs", "logs", "lot"]
for w in new: assert tuple(tk.encode(w).tokens) == encode(w), w
json.dump(dict(corpus=start, letters=letters, merges=merges, vocab=vocab, steps=steps, trace={w: trace(w) for w in new}, longest={w: longest(w, vocab) for w in new}, library="same merges, same cuts"),
          open(os.path.join(H, "out/toy.json"), "w"), indent=1)
for s in steps: print(s["symbols"], s["words"], s["pairs"][:6])
for w in new: print(w, trace(w), longest(w, vocab))
print(letters, len(vocab))
