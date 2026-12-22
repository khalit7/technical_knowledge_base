"""bones.py: does robin join " b" + "ones"? (2026-12-22, review round 3) -> out/bones.json
nice -n 19 <llm_training venv>/bin/python bones.py   (CPU, 2 threads)
Fixed before running: words robin itself cuts in two whose form without the final s is one token (" bones" -> " bone"), whose form with s occurs at least 5 times in the first 4 million held-out tokens;
words whose first piece is already the singular (" cat" + "s") are left out; eight sentence openings. After every block we take the running sum at the last piece and rank the whole word (" bone", its own running sum in the same sentence) among
all candidate whole words: the 300 commonest word tokens plus every singular. Baselines: the last piece alone ("ones" without " b"); the first piece alone; the last piece after a
WRONG first piece (another cut word's, 5 shifts of the list); and the two separate vectors simply added ("added", each centred and scaled to length 1; "added raw", before that). Each version is centred by its own mean: the candidates by
theirs, the cut words by the mean over all cut words, the last pieces by theirs."""
import json, os, sys, torch, numpy as np
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"))
import common as C
torch.set_grad_enabled(False); torch.set_num_threads(2)
SENT = ["The dog saw the", "Tim looked at the", "She put away the", "He found some", "They wanted the", "Mom talked about the", "One day a girl saw the", "He did not like the"]
rb = C.load("robin-base", device="cpu").eval(); cnt = np.load(os.path.expanduser("~/kb_data/llm_architecture/l1/robin_counts.npy")); dec = lambda i: C.tokenizer().decode([int(i)])
tok = [(w, i) for i in np.argsort(-cnt[:4096]) for w in [dec(i)] if w.startswith(" ") and w[1:].isalpha() and w[1:].isascii() and w[1:].islower() and len(w) > 3]
val = C.load_bin("val"); text = C.decode([int(x) for x in val[:4000000]]).split()
from collections import Counter
seen = Counter(x.strip('.,!?"') for x in text)
cut = [(w, C.encode(w + "s"), i) for w, i in tok if len(C.encode(w + "s")) == 2 and seen[w[1:] + "s"] >= 5]
direct = [w for w, e, i in cut if e[0] == i]; cut = [(w, e, i) for w, e, i in cut if e[0] != i]      # " cat"+"s" keeps the word as piece 1: not our case
cand = [i for w, i in tok[:300]]; cand += [i for _, _, i in cut if i not in cand]; pos = {i: k for k, i in enumerate(cand)}; print(len(cut), "cut words,", len(cand), "candidates; keep the singular as piece 1:", len(direct)); print([(w, [dec(x) for x in e]) for w, e, _ in cut][:40])
def vec(ends):
    out = []
    for s in SENT:
        b = [C.EOT] + C.encode(s); out.append(torch.stack([torch.stack([h[0, -1] for h in rb(torch.tensor([b + e]), record="hidden")[3]["hidden"]]) for e in ends], 1))
    return torch.stack(out).float()       # sentence x depth x word x width
n = lambda v: (v - v.mean(2, keepdim=True)) / (v - v.mean(2, keepdim=True)).norm(dim=-1, keepdim=True)
W = n(vec([[i] for i in cand])); S = n(vec([e for _, e, _ in cut])); a_, f_ = vec([e[1:] for _, e, _ in cut]), vec([e[:1] for _, e, _ in cut]); A, F = n(a_), n(f_); N = len(cut)
wrong = [n(vec([[cut[(j + k) % N][1][0], cut[j][1][1]] for j in range(N)])) for k in (17, 37, 59, 83, 101)]; t = torch.tensor([pos[i] for _, _, i in cut]); r = {}
for k, V in (("cut", S), ("alone", A), ("first piece alone", F), ("added", n(A + F)), ("added raw", n(a_ + f_)), *((f"wrong {i}", v) for i, v in enumerate(wrong))):
    z = torch.einsum("sdwc,sdvc->sdwv", V, W); own = z.gather(-1, t[None, None, :, None].expand(z.shape[0], z.shape[1], -1, 1)); rk = (z > own).sum(-1) + 1      # sentence x depth x word
    r[k] = dict(first=[round(float(x), 3) for x in (rk == 1).float().mean((0, 2))], median=[float(rk[:, d].float().flatten().median()) for d in range(rk.shape[1])], bone=[[int(x) for x in rk[:, d, [w for w, _, _ in cut].index(" bone")]] for d in range(rk.shape[1])])
    m = z.mean(0)[:, [w for w, _, _ in cut].index(" bone")]; r[k]["bone_top"] = [[dec(cand[int(j)]) for j in m[d].topk(5).indices] for d in range(len(m))]
    print(k, json.dumps(r[k], ensure_ascii=False))
w5 = [r.pop(f"wrong {i}")["first"] for i in range(5)]; r["wrong first piece"] = dict(first=[round(sum(x) / 5, 3) for x in zip(*w5)]); print("wrong", r["wrong first piece"], "last pieces", len({e[1] for _, e, _ in cut}))
U = rb.wte.weight.float()[:4096]; U = U / U.norm(dim=-1, keepdim=True); k, m, w, q = (U[C.encode(x)[0]] for x in (" king", " man", " woman", " queen")); g = torch.Generator().manual_seed(0); a, b = torch.randint(257, 4096, (2, 20000), generator=g)
r["king"] = dict(queen_before=float(k @ q), queen_after=float(torch.nn.functional.cosine_similarity(k - m + w, q, 0)), king_after=float(torch.nn.functional.cosine_similarity(k - m + w, k, 0)), step=float((w - m).norm()), random_distance=float((U[a] - U[b]).norm(dim=-1).mean())); print(r["king"])
json.dump(dict(words=[[w, [dec(x) for x in e]] for w, e, _ in cut], candidates=len(cand), sentences=SENT, **r), open(os.path.join(H, "out/bones.json"), "w"), indent=0, ensure_ascii=False)
