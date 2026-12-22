"""split.py: do the early layers join a word that was cut in two? Common words that are ONE token are also fed as TWO, in the
same sentences, and after every block we ask which of the whole words the split word's last vector is closest to. -> out/split.json
sh ../../../src/lesson0/gpu1.sh arch-l1 <llm_training venv>/bin/python split.py   (a minute; float32)
Three versions of each sentence end on the word: whole (one token), split (left + right piece), right (the right piece alone: how far
the ending gives the word away without its beginning). Vectors are centred by the mean over words of their own version, layer and
sentence, so that what all words share does not count. Chance is 1 in the number of words."""
import json, os, sys, torch
import numpy as np
from collections import Counter
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"))
import common as C
from transformers import AutoModelForCausalLM, AutoTokenizer
torch.set_grad_enabled(False); torch.set_num_threads(4)
N, REV = "Qwen/Qwen2.5-0.5B-Instruct", "7ae557604adf67be50417f59c2c2f167def9a775"
SENT = ["One day they talked about the word", "Lily looked at the paper and read", "He could not stop thinking about"]
NW = 200
rb = C.load("robin-base"); tk = AutoTokenizer.from_pretrained(N, revision=REV); qw = AutoModelForCausalLM.from_pretrained(N, revision=REV, dtype=torch.float32).cuda().eval()
keep = {}; qw.model.layers[-1].register_forward_hook(lambda mo, i, o: keep.__setitem__("h", o[0] if isinstance(o, tuple) else o))
def s_robin(x): return [h[0, -1] for h in rb(x, record="hidden")[3]["hidden"]]
def s_guest(x):
    hs = qw(x, output_hidden_states=True, logits_to_keep=1).hidden_states; return [h[0, -1] for h in hs[:-1]] + [keep["h"][0, -1]]
cnt = np.load(os.path.expanduser("~/kb_data/llm_architecture/l1/robin_counts.npy")); order = np.argsort(-cnt[:4096]); cand = [C.tokenizer().decode([int(i)]) for i in order]
cand = [w for w in cand if w.startswith(" ") and w[1:].isalpha() and w[1:].islower() and len(w) >= 6]    # commonest first, five letters or more
out = dict(sentences=SENT)
for name, enc, run, pre in (("robin", C.encode, s_robin, [C.EOT]), ("guest", lambda s: tk(s).input_ids, s_guest, [])):
    words = []
    for w in cand:
        if len(enc(w)) != 1: continue
        for c in sorted(range(2, len(w) - 1), key=lambda c: abs(c - (len(w) + 1) / 2)):     # the cut nearest the middle that gives two tokens
            l, r = enc(w[:c]), enc(w[c:])
            if len(l) == len(r) == 1: words.append((w, enc(w), l + r, w[:c], w[c:])); break
        if len(words) == NW: break
    n = len(words); acc = {"split": 0, "right": 0}; own = 0; other = 0
    for s in SENT:
        base = pre + enc(s); V = {}
        for k, f in (("whole", lambda q: q[1]), ("split", lambda q: q[2]), ("right", lambda q: q[2][1:])):
            v = torch.stack([torch.stack(run(torch.tensor([base + f(q)], device="cuda"))) for q in words], 1).float()   # layers x words x width
            v = v - v.mean(1, keepdim=True); V[k] = v / v.norm(dim=-1, keepdim=True)
        for k in acc:
            sim = V[k] @ V["whole"].transpose(1, 2); acc[k] = acc[k] + (sim.argmax(-1) == torch.arange(n, device="cuda")).float().mean(1) / len(SENT)
            if k == "split": d = sim.diagonal(dim1=1, dim2=2).mean(1); own = own + d / len(SENT); other = other + (sim.sum((1, 2)) - sim.diagonal(dim1=1, dim2=2).sum(1)) / (n * (n - 1)) / len(SENT)
    out[name] = dict(words=n, blocks=len(own) - 1, split=[round(float(x), 3) for x in acc["split"]], right=[round(float(x), 3) for x in acc["right"]], cos_own=[round(float(x), 3) for x in own], cos_other=[round(float(x), 3) for x in other], distinct_endings=len({q[4] for q in words}), examples=[[q[3], q[4]] for q in words[:30]])
    print(name, json.dumps(out[name], ensure_ascii=False))
# used, not only readable? the capital question with the country whole and cut in two
CAP = "France Paris,Italy Rome,Japan Tokyo,Germany Berlin,Spain Madrid,Russia Moscow,Egypt Cairo,Greece Athens,Austria Vienna,Portugal Lisbon,Cuba Havana,China Beijing,Poland Warsaw,Ireland Dublin,Norway Oslo,Sweden Stockholm,Finland Helsinki,Denmark Copenhagen,Hungary Budapest,Turkey Ankara,Iran Tehran,Iraq Baghdad,Thailand Bangkok,Vietnam Hanoi,Kenya Nairobi,Peru Lima,Chile Santiago,Argentina Buenos,Colombia Bogot,Lebanon Beirut,Syria Damascus,Ukraine Kyiv,Belgium Brussels,Canada Ottawa,Australia Canberra".split(",")
rows = []
for x in CAP:
    a, b = x.split(); a, b = " " + a, " " + b; enc = lambda s: tk(s).input_ids
    if len(enc(a)) != 1: continue
    cut = None
    for c in sorted(range(2, len(a) - 1), key=lambda c: abs(c - (len(a) + 1) / 2)):
        if len(enc(a[:c])) == len(enc(a[c:])) == 1: cut = c; break
    if cut is None: continue
    t = enc(b)[0]; r = [a, a[:cut] + "|" + a[cut:], b]
    for mid in (enc(a), enc(a[:cut]) + enc(a[cut:]), enc(a[cut:])):
        p = qw(torch.tensor([enc("The capital of") + mid + enc(" is the city of")], device="cuda")).logits[0, -1].softmax(-1); r += [round(float(p[t]), 3), int((p > p[t]).sum()) + 1]
    rows.append(r)
out["capitals"] = dict(prompt="The capital of X is the city of", rows=rows, n=len(rows), first_whole=sum(r[4] == 1 for r in rows), first_split=sum(r[6] == 1 for r in rows), first_right=sum(r[8] == 1 for r in rows))
print({k: v for k, v in out["capitals"].items()})
json.dump(out, open(os.path.join(H, "out/split.json"), "w"), indent=0, ensure_ascii=False)
