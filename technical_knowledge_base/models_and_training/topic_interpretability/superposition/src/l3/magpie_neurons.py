"""magpie_neurons.py (lesson 3): are magpie's MLP neurons polysemantic over the world's labelled concepts?

Corpus (built here, deterministic, in the formats magpie was trained on: src/world/magpie/gen_corpus.py): person-fact
documents (every second person: 300, training templates 0 to 6), world facts (town in country, capitals, languages), indirect-object
sentences (training names and templates), repeated codes, greater-than years, brackets, and TinyStories validation text.
Every token gets at most one concept label from the text that produced it (10 concepts, CONCEPTS below); frame words,
punctuation and story text have none. Position 0 (<|endoftext|>) is never scored.

Per model, per block: every MLP neuron's value after GELU (blocks.b.mlp.hook_post) on every token; its top K tokens;
a concept "counts" for the neuron if it holds at least MIN_SHARE of the top K and at least LIFT times its share of all
tokens. Neuron class: 0 concepts (its strongest tokens are mostly unlabelled), 1 (one labelled concept), 2+ (several).
Models: magpie seeds 0, 1, 2 at step 7539 (trained) and step 0 (untrained control). Second control: as many random
directions in the same 1,536-number space as there are neurons (Gaussian, unit length, seed 0), each scored the same way
(is the neuron basis special?). Third: the residual stream after each block, its 384 coordinates against 384 random
directions. Sensitivity (K, MIN_SHARE, LIFT) in the output for Advanced.
CPU, nice 15, 8 threads. Usage: $IT_WORLD/venv/bin/python magpie_neurons.py  -> out/magpie_neurons.json"""
import json, os, random, sys, time
import numpy as np, torch
torch.set_num_threads(8)
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "out")
WORLD = os.path.normpath(os.path.join(H, "..", "..", "..", "src", "world", "magpie"))
sys.path.insert(0, WORLD)
from model import load                                          # noqa: E402
import gen_corpus as GC                                         # noqa: E402  (constants only)
from tokenizers import Tokenizer                                # noqa: E402
IT = os.environ.get("IT_WORLD", os.path.expanduser("~/kb_data/interp/world"))
T = Tokenizer.from_file(os.path.join(WORLD, "tokenizer.json"))
F = json.load(open(os.path.join(IT, "magpie", "facts.json"))); TP = F["templates"]
C = json.load(open(os.path.join(WORLD, "..", "out", "magpie_corpus.json")))
CONCEPTS = ["person", "town", "country", "language", "job", "pet", "year", "story name", "code", "bracket"]
CI = {c: i for i, c in enumerate(CONCEPTS)}
K_MAIN, SHARE_MAIN, LIFT_MAIN = 50, 0.2, 3.0

def labelled(parts):
    """parts: list of (text, concept or None) -> ids (with <|endoftext|> first) and one label per token (-1 = none)."""
    text, spans = "", []
    for s, c in parts:
        spans.append((len(text), len(text) + len(s), c)); text += s
    e = T.encode(text); lab = [-1] * (len(e.ids) + 1)
    for i, (a, b) in enumerate(e.offsets):
        for (x, y, c) in spans:
            if c is not None and x <= b - 1 < y: lab[i + 1] = CI[c]
    return [0] + e.ids, lab

def fact(rel, t, p):
    """one person-fact sentence, the name and the answer labelled."""
    tp = TP[rel][t]; s = tp.format(p="\x00", a="\x01")
    out, cur = [], ""
    for ch in s:
        if ch == "\x00": out += [(cur, None), (p["first"], "person"), (" ", None), (p["surname"], "person")]; cur = ""
        elif ch == "\x01": out += [(cur, None), (str(p[rel]), "year" if rel == "year" else rel)]; cur = ""
        else: cur += ch
    return out + [(cur, None)]

def corpus():
    R = random.Random(303); docs = []
    tr = [t for t in F["train_templates"] if t != 7]           # template 7 is the question form
    for p in F["people"][::2]:                                  # 300 of the 600 people, every rung
        rels = ["town", "job", "pet", "year"] + ([] if p["two_hop"] else ["country"])
        R.shuffle(rels)
        for chunk in (rels[:2], rels[2:]):
            parts = []
            for k, r in enumerate(chunk):
                if k: parts.append((" ", None))
                parts += fact(r, R.choice(tr), p)
            docs.append(("person facts", *labelled(parts)))
    for town in F["towns"]:
        tp = TP["town_country"][R.choice(tr)]; a, rest = tp.split("{t}"); b, c = rest.split("{a}")
        docs.append(("world facts", *labelled([(a, None), (town, "town"), (b, None), (F["town_country"][town], "country"), (c, None)])))
    for co in F["countries"]:
        for rel, val, lab in (("capital", co["capital"], "town"), ("language", co["language"], "language")):
            for _ in range(8):
                tp = TP[rel][R.choice(tr)]; a, rest = tp.split("{c}"); b, c = rest.split("{a}")
                docs.append(("world facts", *labelled([(a, None), (co["name"], "country"), (b, None), (val, lab), (c, None)])))
    names = C["ioi_names_train"]; places = GC.IOI_PLACES + F["towns"]
    for _ in range(400):
        x, y = R.sample(names, 2); tp = GC.IOI_T[R.choice(GC.IOI_TRAIN_T)]; order = R.choice(["ABBA", "BABA"])
        io, s = (x, y); A, B = (io, s) if order == "ABBA" else (s, io)
        place = R.choice(places); s_ = tp.replace("{A} and {B}", "\x00 and \x01").replace("{B}", "\x02").replace("{P}", "\x03").replace("{O}", R.choice(GC.IOI_OBJ))
        parts, cur = [], ""
        for ch in s_ + " \x04.":
            if ch in "\x00\x01\x02\x03\x04":
                parts.append((cur, None)); cur = ""
                v = {"\x00": A, "\x01": B, "\x02": s, "\x03": place, "\x04": io}[ch]
                parts.append((v, "town" if ch == "\x03" and place in F["towns"] else (None if ch == "\x03" else "story name")))
            else: cur += ch
        parts.append((cur, None)); docs.append(("indirect object", *labelled(parts)))
    pre, mid, end = T.encode("Here is a code:").ids, T.encode(". Again:").ids, T.encode(".").ids
    rng = np.random.default_rng(303)
    for _ in range(120):
        Ln = int(rng.integers(10, 61)); seq = rng.integers(300, 8192, Ln).tolist()
        ids = [0] + pre + seq + mid + seq + end
        lab = [-1] * (1 + len(pre)) + [CI["code"]] * Ln + [-1] * len(mid) + [CI["code"]] * Ln + [-1] * len(end)
        docs.append(("code", ids, lab))
    for _ in range(300):
        c = R.choice([17, 18]); y1 = R.randint(2, 97); y2 = R.randint(y1 + 1, 99)
        tp = R.choice(GC.GT_T).replace("{E}", R.choice(GC.GT_EVENTS)); a, rest = tp.split("{Y1}"); b, cc = rest.split("{Y2}")
        docs.append(("greater-than", *labelled([(a, None), (f"{c}{y1:02d}", "year"), (b, None), (f"{c}{y2:02d}", "year"), (cc, None)])))
    BRK = set("()[]{}\"")
    for _ in range(300):
        s = "The list " + GC.brackets(R, R.randint(1, 4)) + " is done."
        docs.append(("brackets", *labelled([(ch, "bracket" if ch in BRK else None) for ch in s])))
    ts = np.fromfile(os.path.join(IT, "magpie", "data", "ts_val.bin"), dtype=np.uint16)
    for k in range(300):
        ids = ts[500_000 + k * 1000: 500_000 + k * 1000 + 128].astype(int).tolist()   # away from the evaluation set's rows
        docs.append(("tinystories", ids, [-1] * 128))
    return docs

def classify(A, lab, base, K, share, lift):
    """A: [N, U] values; returns per unit: number of concepts that count, the top concept, its share of the top K."""
    top = torch.topk(A, K, dim=0).indices.T                    # [U, K]
    L = lab[top]                                               # [U, K]
    cnt = torch.stack([(L == c).sum(1) for c in range(len(CONCEPTS))], 1).float()   # [U, C]
    sh = cnt / K
    ok = (sh >= share) & (sh >= lift * base[None, :])
    return ok.sum(1), sh.argmax(1), sh.max(1).values, ok

def classify_mid(A, lab, base, share, lift, lo=0.3, hi=0.6, n=50, seed=0):
    """The same rule on up to n tokens drawn from the middle of each unit's range (lo to hi times its maximum), not its top:
    Bricken et al. 2023 warn that units can look like one thing at the top and several lower down."""
    g = torch.Generator().manual_seed(seed); mx = A.max(0).values; U = A.shape[1]; res = torch.zeros(U, dtype=torch.long); used = 0
    for u in range(U):
        idx = ((A[:, u] >= lo * mx[u]) & (A[:, u] <= hi * mx[u])).nonzero().flatten()
        if len(idx) < 10: res[u] = -1; continue
        idx = idx[torch.randperm(len(idx), generator=g)[:n]]; used += 1
        sh = torch.stack([(lab[idx] == c).float().mean() for c in range(len(CONCEPTS))])
        res[u] = int(((sh >= share) & (sh >= lift * base)).sum())
    return res

@torch.inference_mode()
def acts(model, docs, names):
    out = {n: [] for n in names}; keep = []
    def hook_fn(t, hook): out[hook.name].append(t[0, 1:].float().clone())
    for _, ids, _ in docs:
        model.run_with_hooks(torch.tensor(ids)[None], fwd_hooks=[(n, hook_fn) for n in names])
    return {n: torch.cat(v) for n, v in out.items()}

def main():
    t0 = time.time(); docs = corpus()
    SMOKE = os.environ.get("SMOKE") == "1"
    if SMOKE: docs = docs[::10]
    lab = torch.tensor([l for _, _, ls in docs for l in ls[1:]])
    kinds = [k for k, ids, _ in docs for _ in ids[1:]]
    assert all(len(ids) == len(ls) <= 256 for _, ids, ls in docs), "label length mismatch or too long"
    N = len(lab); base = torch.stack([(lab == c).float().mean() for c in range(len(CONCEPTS))])
    info = dict(docs={k: sum(1 for d in docs if d[0] == k) for k in dict.fromkeys(d[0] for d in docs)}, tokens=N,
                tokens_by_kind={k: kinds.count(k) for k in dict.fromkeys(kinds)},
                concept_tokens={c: int((lab == i).sum()) for i, c in enumerate(CONCEPTS)}, unlabelled=int((lab == -1).sum()))
    print(info, flush=True)
    for c in range(len(CONCEPTS)): assert (lab == c).sum() > (10 if SMOKE else 100), CONCEPTS[c]
    nb = 6; neur = [f"blocks.{b}.mlp.hook_post" for b in range(nb)]; resid = [f"blocks.{b}.hook_resid_post" for b in range(nb)]
    gen = torch.Generator().manual_seed(0)
    Rn = torch.randn(1536, 1536, generator=gen); Rn /= Rn.norm(dim=0, keepdim=True)
    Rr = torch.randn(384, 384, generator=gen); Rr /= Rr.norm(dim=0, keepdim=True)
    SENS = [(20, 0.2, 3.0), (50, 0.1, 3.0), (50, 0.3, 3.0), (100, 0.2, 3.0), (50, 0.2, 2.0), (50, 0.2, 5.0)]
    res = dict(concepts=CONCEPTS, rule=dict(K=K_MAIN, min_share=SHARE_MAIN, lift=LIFT_MAIN), corpus=info, base=[round(float(v), 4) for v in base], models={})
    examples = {}
    for seed in ((0,) if SMOKE else (0, 1, 2)):
        for step in ((7539,) if SMOKE else (7539, 0)):
            key = f"s{seed}_{'trained' if step else 'untrained'}"; t1 = time.time()
            m = load(os.path.join(IT, "magpie", "runs", f"magpie_s{seed}", f"ckpt_{step}.pt"), "cpu")
            a = acts(m, docs, neur + resid); r = dict(blocks=[])
            for b in range(nb):
                A = a[neur[b]]; assert A.shape == (N, 1536) and torch.isfinite(A).all()
                row = {}
                for nm, M in (("neurons", A), ("random", A @ Rn)):
                    nc, tc, ts_, ok = classify(M, lab, base, K_MAIN, SHARE_MAIN, LIFT_MAIN)
                    row[nm] = dict(hist=[int((nc == 0).sum()), int((nc == 1).sum()), int((nc >= 2).sum())],
                                   n_concepts_hist=[int((nc == j).sum()) for j in range(5)],
                                   per_concept=[int(ok[:, c].sum()) for c in range(len(CONCEPTS))],
                                   mean_top_share=round(float(ts_.mean()), 4),
                                   sens=[[int((cc == 0).sum()), int((cc == 1).sum()), int((cc >= 2).sum())] for cc in
                                         (classify(M, lab, base, k, s_, l_)[0] for k, s_, l_ in SENS)])
                    if nm == "neurons":
                        mid = classify_mid(M, lab, base, SHARE_MAIN, LIFT_MAIN)
                        row[nm]["mid_hist"] = [int((mid == -1).sum()), int((mid == 0).sum()), int((mid == 1).sum()), int((mid >= 2).sum())]
                        row[nm]["top1_mid2plus"] = int(((nc == 1) & (mid >= 2)).sum())
                    if nm == "neurons" and seed == 0 and step:
                        # pairs of concepts that share a neuron
                        pair = torch.zeros(len(CONCEPTS), len(CONCEPTS), dtype=torch.long)
                        for u in (nc >= 2).nonzero().flatten().tolist():
                            cs = ok[u].nonzero().flatten().tolist()
                            for i in cs:
                                for j in cs:
                                    if i < j: pair[i, j] += 1
                        row["pairs"] = pair.tolist()
                        row["poly_units"] = [(u, ok[u].nonzero().flatten().tolist(), round(float(A[:, u].max()), 3)) for u in (nc >= 2).nonzero().flatten().tolist()]
                        row["mono_units"] = [(u, int(tc[u]), round(float(ts_[u]), 2)) for u in (nc == 1).nonzero().flatten().tolist()]
                        examples[b] = A                                # keep seed 0's values for the example cards
                R_ = a[resid[b]]
                for nm, M in (("resid", R_), ("resid_random", R_ @ Rr)):
                    nc, tc, ts_, ok = classify(torch.cat([M, -M], 1), lab, base, K_MAIN, SHARE_MAIN, LIFT_MAIN)   # both signs: a stream coordinate has no preferred sign
                    row[nm] = dict(hist=[int((nc == 0).sum()), int((nc == 1).sum()), int((nc >= 2).sum())], mean_top_share=round(float(ts_.mean()), 4))
                r["blocks"].append(row)
            res["models"][key] = r
            print(key, "neurons", [x["neurons"]["hist"] for x in r["blocks"]], "random", [x["random"]["hist"] for x in r["blocks"]], round(time.time() - t1), "s", flush=True)
            if seed == 0 and step and not SMOKE:
                torch.save(dict(acts={b: examples[b].half() for b in examples}, lab=lab, docs=docs), os.path.expanduser("~/kb_data/interp/l3/magpie_s0_neurons.pt"))
    res["seconds"] = round(time.time() - t0)
    json.dump(res, open(os.path.join(OUT, "magpie_neurons_smoke.json" if SMOKE else "magpie_neurons.json"), "w"), separators=(",", ":"))
    print("done", res["seconds"], "s")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "corpus":
        d = corpus(); lab = [l for _, _, ls in d for l in ls[1:]]
        print(len(d), len(lab), {c: lab.count(i) for i, c in enumerate(CONCEPTS)}, lab.count(-1))
        for k in ("person facts", "world facts", "indirect object", "code", "greater-than", "brackets"):
            x = next(z for z in d if z[0] == k)
            print(k, [(T.id_to_token(i), CONCEPTS[l] if l >= 0 else "") for i, l in zip(x[1][1:40], x[2][1:40])])
    else:
        main()
