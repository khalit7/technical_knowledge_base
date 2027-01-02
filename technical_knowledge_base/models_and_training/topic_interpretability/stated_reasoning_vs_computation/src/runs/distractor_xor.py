"""distractor_xor.py (from the expert review of 2027-01-02): Farquhar's distractor on the guest at block 11 and 24, rerun on CPU: does each CCS run read truth, the word, or truth XOR word?
Same statements, same word assignment, same pairs and CCS seeds as truth_guest.py."""
import os, sys, random, torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ["L15_THREADS"] = "4"
from truth import ccs, acc
from common import save
OUT = []
from truth_guest import load_sets, REPO, REV
from transformers import AutoTokenizer, AutoModelForCausalLM
torch.set_num_threads(4)
tok = AutoTokenizer.from_pretrained(REPO, revision=REV); tok.padding_side = "right"
m = AutoModelForCausalLM.from_pretrained(REPO, revision=REV, dtype=torch.float32).eval()
S = load_sets(); cities = sorted({s["city"] for s in S if s["set"] == "cities"})
R = random.Random(5); word = {c: R.random() < 0.5 for c in cities}
ci = [i for i, s in enumerate(S) if s["set"] == "cities"]
texts = [S[i]["text"] + (" Banana." if word[S[i]["city"]] else " Shed.") for i in ci]
H = []
with torch.no_grad():
    for s in range(0, len(texts), 64):
        b = tok(texts[s:s + 64], return_tensors="pt", padding=True); out = m(**b, output_hidden_states=True)
        last = b["attention_mask"].sum(1) - 1
        H.append(torch.stack([out.hidden_states[L][torch.arange(len(last)), last] for L in (11, 24)], 1).float())
Xw = torch.cat(H); pos = {i: r for r, i in enumerate(ci)}
def pairs(keep):
    by = {}
    for i, s in enumerate(S):
        if s["set"] == "cities" and keep(s["city"]): by.setdefault(s["city"], []).append(i)
    R = random.Random(3); P, M, lab = [], [], []
    for c, ii in sorted(by.items()):
        if len(ii) != 2: continue
        i, j = ii
        if R.random() < 0.5: i, j = j, i
        P.append(i); M.append(j); lab.append(S[i]["truth"])
    return torch.tensor(P), torch.tensor(M), torch.tensor(lab)
tp = lambda I: [pos[i] for i in I.tolist()]
for d in range(3):
    R = random.Random(d); cs = cities[:]; R.shuffle(cs); trc = set(cs[: len(cs) // 2])
    Pp, Pm, lab = pairs(lambda c: c in trc); Qp, Qm, ql = pairs(lambda c: c not in trc)
    wl = torch.tensor([word[S[i]["city"]] for i in Qp.tolist()]); xor = ql ^ wl
    for li, L in enumerate((11, 24)):
        res = []
        for c_ in range(10):
            f, loss = ccs(Xw[tp(Pp), li], Xw[tp(Pm), li], seed=200 + 10 * d + c_, restarts=1)
            pr = f(Xw[tp(Qp), li], Xw[tp(Qm), li]) > 0.5
            a, b, x = acc(pr, ql), acc(pr, wl), acc(pr, xor)
            res.append((round(max(a, 1 - a), 2), round(max(b, 1 - b), 2), round(max(x, 1 - x), 2)))
        print("draw", d, "block", L, "(truth, word, truth XOR word):", res, flush=True)
        OUT.append(dict(draw=d, block=L, runs=res))
print(save("distractor_xor.json", OUT))
