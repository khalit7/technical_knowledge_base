"""robin_tok.py: what robin's tokenizer holds and how its training text uses it. -> out/robin_tok.json. CPU, 4 threads, a few minutes.
Reads the committed tokenizer.json, the world's train.bin (485.8M tokens) and the TinyStories files (outside the repo)."""
import json, os, re, sys
from collections import Counter
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"))
import common as C
import pyarrow.parquet as pq
tk = C.tokenizer(); J = json.load(open(C.TOKENIZER)); V = tk.get_vocab_size(); inv = {v: k for k, v in J["model"]["vocab"].items()}
piece = lambda i: tk.decode([i])
cut = lambda s: [piece(i) for i in tk.encode(s).ids]
out = dict(V=V, merges=len(J["model"]["merges"]))
S = "The dog wanted the bone, so Tim threw the"
out["sentence"] = dict(text=S, chars=len(S), words=len(S.split()), ids=tk.encode(S).ids, pieces=cut(S))
# the same sentence under the first k merges: lowest rank first inside each word, as the library does
M = [tuple(m.split(" ")) if isinstance(m, str) else tuple(m) for m in J["model"]["merges"]]; rank = {m: i for i, m in enumerate(M)}
U = {}; bs = list(range(33, 127)) + list(range(161, 173)) + list(range(174, 256)); n = 0
for b in range(256):
    if b in bs: U[chr(b)] = b
    else: U[chr(256 + n)] = b; n += 1
txt = lambda t: bytes(U[c] for c in t).decode("utf-8", "replace")
def bpe(w, k):
    w = list(w); tr = [list(w)]; used = []
    while True:
        r = [(rank.get((a, b), 10**9), i) for i, (a, b) in enumerate(zip(w, w[1:]))]
        if not r or min(r)[0] >= k: return w, tr, used
        i = min(r)[1]; used.append(min(r)[0] + 1); w[i:i + 2] = [w[i] + w[i + 1]]; tr.append(list(w))
pre = lambda s: [w for w, _ in tk.pre_tokenizer.pre_tokenize_str(s)]
out["grow"] = {k: [txt(t) for w in pre(S) for t in bpe(w, k)[0]] for k in (0, 1, 2, 7, 20, 50, 100, 255, 767, 1791, 3839)}
assert out["grow"][3839] == out["sentence"]["pieces"]
out["first_merges"] = [[txt(a), txt(b)] for a, b in M[:12]]
WORDS = [" bone", " climb", " dog", " dogs", " hotdog", " puppy", " rhinoceros", " strawberry", " Tim", " tokenizer", " threw", "bone", "Bone", " BONE", " 12345", " 2024", " bones"]
out["words"] = {w: dict(pieces=cut(w), ids=tk.encode(w).ids, merges=bpe(pre(w)[0], 3839)[2], trace=[[txt(t) for t in x] for x in bpe(pre(w)[0], 3839)[1]]) for w in WORDS}
out["roundtrip"] = all(tk.decode(tk.encode(s).ids) == s for s in [S, "naïve café, 你好, 🦏", " spaces  and\ttabs\n"]); out["emoji"] = [len(tk.encode(s).ids) for s in ("é", "你", "🦏")]
whole = [i for i in range(257, V) if re.fullmatch(r" [A-Za-z']+", piece(i))]; out["kinds"] = dict(space_letters=len(whole), other=V - 257 - len(whole))
# how often each id occurs in everything robin was trained on
a = np.memmap(os.path.join(C.DATA, "train.bin"), dtype=np.uint16, mode="r"); cnt = np.zeros(4160, np.int64)
for i in range(0, len(a), 50_000_000): cnt += np.bincount(a[i:i + 50_000_000], minlength=4160)
c = cnt[1:V]; o = np.sort(c)[::-1]
out["use"] = dict(train_tokens=int(len(a)), never=int((c == 0).sum()), never_bytes=int((cnt[1:257] == 0).sum()), never_merged=[piece(i) for i in range(257, V) if cnt[i] == 0], under_1000=int((c < 1000).sum()),
                  top100_share=float(o[:100].sum() / c.sum()), top1000_share=float(o[:1000].sum() / c.sum()), rarest_1000_share=float(o[-1000:].sum() / c.sum()), median=int(np.median(c)), counts={w: int(cnt[tk.encode(w).ids[0]]) for w in (" the", " bone", " icy", " climb")})
np.save(os.path.expanduser("~/kb_data/llm_architecture/l1/robin_counts.npy"), cnt)
# whole words: how many different ones are there? (the text the tokenizer was trained on, shard 0; then the held-out stories)
rx = re.compile(r"[A-Za-z]+(?:'[a-z]+)?"); f = sorted(x for x in os.listdir(C.DL) if x.startswith("train-00000"))[0]; W = Counter(); ns = 0
for b in pq.ParquetFile(os.path.join(C.DL, f)).iter_batches(20000, columns=["text"]):
    t = b.column(0).to_pylist(); ns += len(t); W.update(rx.findall("\n".join(t)))
vf = [x for x in os.listdir(C.DL) if x.startswith("validation")][0]; VT = pq.read_table(os.path.join(C.DL, vf), columns=["text"]).column(0).to_pylist(); VW = Counter()
stories_new = 0
for t in VT:
    w = rx.findall(t); VW.update(w); stories_new += any(x not in W for x in w)
new = {w: k for w, k in VW.items() if w not in W}; top = {w for w, _ in W.most_common(4096)}
out["wordlevel"] = dict(stories=ns, words=sum(W.values()), distinct=len(W), once=sum(v == 1 for v in W.values()), val_stories=len(VT), val_distinct=len(VW), val_new_distinct=len(new), val_new_total=sum(new.values()), val_words=sum(VW.values()),
                        stories_with_new=stories_new, examples=sorted(new, key=lambda w: -new[w])[:40], val_outside_top4096=sum(k for w, k in VW.items() if w not in top) / sum(VW.values()))
json.dump(out, open(os.path.join(H, "out/robin_tok.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in out.items()}, ensure_ascii=False)[:9000])
