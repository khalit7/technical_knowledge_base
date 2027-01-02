"""town_probe.py: does the stream at the name hold the town in a form shared across people, or only who the person is?

A linear reader trained on some people can name the town of OTHER people only if the vector carries a town code that is the
same for everyone who lives there; a vector that only says "this is Wade Vesrow" gives it nothing to generalise from.
For one seed: run "<name> lives in the town of" (template 0) for all 600 people; take the stream at the name's pieces
(mean over the pieces, and the last piece) before block 1 and after each block. Labels: the person's town (48 classes).
Train a multinomial logistic regression (full batch, 300 steps of Adam lr 0.05, weight decay 1e-3, inputs standardised on
the training people) on half of the people magpie answers right (split by a fixed shuffle, Random(11)), test on the other
half; also test on the people of rungs 1 and 10 (whose towns magpie does not know). Repeated for 3 splits (Random(11, 12, 13)).
Control: the same on untrained magpie (step 0), same people, same splits.
Usage: python town_probe.py <seed> <out.json> [town|country]   (CPU, under a minute)"""
import json, os, random, sys
import torch
HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.join(HERE, "..", "..", "..", "src", "world", "magpie"); sys.path.insert(0, WORLD)
from model import load  # noqa: E402
from tokenizers import Tokenizer  # noqa: E402
torch.set_num_threads(4)
IT = os.environ.get("IT_WORLD", os.path.expanduser("~/kb_data/interp/world"))
seed, outp = int(sys.argv[1]), sys.argv[2]
LAB = sys.argv[3] if len(sys.argv) > 3 else "town"   # "town" (48 classes) or "country" (8)
T = Tokenizer.from_file(os.path.join(WORLD, "tokenizer.json"))
F = json.load(open(os.path.join(IT, "magpie", "facts.json"))); people = F["people"]
TPL = dict(F["templates"])["town"][0].split("{a}")[0].rstrip()
towns = sorted(F["town_country"]) if LAB == "town" else sorted(set(F["town_country"].values())); tix = {t: i for i, t in enumerate(towns)}
enc = lambda s: T.encode(s).ids


def feats(M):
    """[600, 7, D] mean over the name's pieces and [600, 7, D] at its last piece; and who is answered right"""
    fm, fl, right = [], [], []
    with torch.no_grad():
        for p in people:
            q = [0] + enc(TPL.format(p=p["name"])); a = enc(" " + p["town"]); nm = len(enc(p["name"]))
            lg, cache = M.run_with_cache(torch.tensor([q + a[:-1]]))
            st = torch.stack([cache["blocks.0.hook_resid_pre"][0]] + [cache[f"blocks.{b}.hook_resid_post"][0] for b in range(M.cfg.n_layers)])
            fm.append(st[:, 1:1 + nm].mean(1)); fl.append(st[:, nm])
            right.append(all(int(lg[0, len(q) - 1 + j].argmax()) == a[j] for j in range(len(a))))
    return torch.stack(fm), torch.stack(fl), right


def probe(X, y, tr, te_sets):
    mu, sd = X[tr].mean(0), X[tr].std(0) + 1e-6; Z = (X - mu) / sd
    torch.manual_seed(0); W = torch.zeros(X.shape[1], len(towns), requires_grad=True); b = torch.zeros(len(towns), requires_grad=True)
    opt = torch.optim.Adam([W, b], lr=0.05, weight_decay=1e-3)
    for _ in range(300):
        opt.zero_grad(); torch.nn.functional.cross_entropy(Z[tr] @ W + b, y[tr]).backward(); opt.step()
    with torch.no_grad():
        pr = (Z @ W + b).argmax(-1)
        return [round(float((pr[te] == y[te]).float().mean()), 4) for te in te_sets]


y = torch.tensor([tix[p[LAB]] for p in people])
res = {}
for tag, ck in (("trained", "ckpt_7539.pt"), ("untrained", "ckpt_0.pt")):
    M = load(os.path.join(IT, "magpie", "runs", f"magpie_s{seed}", ck))
    fm, fl, right = feats(M)
    if tag == "trained": known = [i for i, r in enumerate(right) if r]
    low = [i for i, p in enumerate(people) if p["rung"] in (1, 10) and not right[i]]
    out = {}
    for kind, X3 in (("mean", fm), ("last", fl)):
        rows = []
        for sp in (11, 12, 13):
            k = known[:]; random.Random(sp).shuffle(k); tr, te = k[: len(k) // 2], k[len(k) // 2:]
            rows.append([probe(X3[:, b], y, torch.tensor(tr), [torch.tensor(te), torch.tensor(low)]) for b in range(X3.shape[1])])
        out[kind] = dict(test_known=[[r[b][0] for r in rows] for b in range(X3.shape[1])], test_low=[[r[b][1] for r in rows] for b in range(X3.shape[1])])
    res[tag] = out
    print(tag, {k: [max(v) for v in out[k]["test_known"]] for k in out}, flush=True)
json.dump(dict(label=LAB, seed=seed, n_known=len(known), n_low=len(low), chance=round(1 / len(towns), 4), res=res), open(outp, "w"), indent=1)
