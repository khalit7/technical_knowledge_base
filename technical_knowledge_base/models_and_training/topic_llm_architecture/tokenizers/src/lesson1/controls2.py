"""controls2.py: is it the RIGHT word that matters in "king - man + woman"? (2026-12-22, review round 2) -> out/controls2.json
nice -n 15 <llm_training venv>/bin/python controls2.py   (CPU, 4 threads)
Every question of controls.py again, with the subtracted word replaced by an unrelated one: a word of lists.py from outside the question's own relation
(pool "lists") or any lower-case word token of robin's / the guest's table among the listed words' neighbours in frequency (pool "table"), 20 draws a question, seed 0.
Input words, the unrelated word and their spellings may not win. "centred": the average row of the table is taken off every row first. first_split: the split words' rate before any block, by whether the ending is unique."""
import json, os, sys, random, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world")); sys.path.insert(0, H); sys.dont_write_bytecode = True
import common as C
from lists import PAIRS, GROUPS
from transformers import AutoModelForCausalLM, AutoTokenizer
torch.set_grad_enabled(False); torch.set_num_threads(4)
N, REV = "Qwen/Qwen2.5-0.5B-Instruct", "7ae557604adf67be50417f59c2c2f167def9a775"
tk = AutoTokenizer.from_pretrained(N, revision=REV); qe = AutoModelForCausalLM.from_pretrained(N, revision=REV, dtype=torch.float32).model.embed_tokens.weight[:len(tk)].clone()
out = {}; DR = 20
for name, E, enc, dec in (("robin", C.load("robin-base", device="cpu").wte.weight.float()[:4096], C.encode, lambda i: C.tokenizer().decode([i])), ("guest", qe, lambda s: tk(s).input_ids, lambda i: tk.decode([i]))):
    raw = [dec(i) for i in range(len(E))]; nm = [x.strip().lower() for x in raw]; same = {}
    for i, n in enumerate(nm): same.setdefault(n, []).append(i)
    one = lambda w: (lambda t: t[0] if len(t) == 1 else None)(enc(" " + w)); unit = lambda M: M / M.norm(dim=-1, keepdim=True).clamp_min(1e-6)
    allw = {w for P in PAIRS.values() for p in P for w in p} | {w for v in GROUPS.values() for w in v}; allw = [w for w in sorted(allw) if one(w) is not None]
    tab = [i for i, x in enumerate(raw) if x.startswith(" ") and x[1:].isalpha() and x[1:].isascii() and x[1:].islower() and len(x) > 3]
    U0 = unit(E); mean_row = U0.mean(0); o = out[name] = dict(mean_row_length=float(mean_row.norm()))
    for ver, U in (("raw", U0), ("centred", unit(U0 - mean_row))):
        rng = random.Random(0); V, bans, want, kind = [], [], [], []; n = 0; rel_of = []
        for rel, P in PAIRS.items():
            P = [p for p in P if one(p[0]) is not None and one(p[1]) is not None]; inrel = {w for p in P for w in p}; pool = [w for w in allw if w not in inrel]
            for a, b in P:
                for c, d in P:
                    if (a, b) == (c, d) or d in (a, b, c): continue
                    n += 1; A, B, S = (U[one(x)] for x in (a, b, c)); ban = sum((same[x.lower()] for x in (a, b, c)), [])
                    def add(k, v, extra=()): V.append(v); bans.append(ban + [i for i in extra if nm[i] != d.lower()]); want.append(d.lower()); kind.append(k)
                    add("start", S); add("plus", S + B); add("minus", S - A); add("full", S + B - A)
                    for _ in range(DR):
                        u = rng.choice(pool); t = rng.choice(tab); X, Y = U[one(u)], U[t]
                        add("minus unrelated, lists", S - X, same[u.lower()]); add("full unrelated, lists", S + B - X, same[u.lower()]); add("full unrelated, table", S + B - Y, same[nm[t]])
        r = {}
        for s in range(0, len(V), 512):
            Z = torch.stack(V[s:s + 512]) @ U.T
            for j in range(len(Z)): Z[j, bans[s + j]] = -99
            for j, m in enumerate(Z.argmax(-1).tolist()): k = kind[s + j]; q = r.setdefault(k, [0, 0]); q[0] += nm[m] == want[s + j]; q[1] += 1
        o[ver] = {k: round(100 * a / b, 1) for k, (a, b) in r.items()}; o["n"] = n; print(name, ver, n, o[ver], flush=True)
sp = json.load(open(os.path.join(H, "out/split.json")))
out["endings"] = {m: dict(words=sp[m]["words"], distinct=sp[m]["distinct_endings"], before=sp[m]["split"][0]) for m in ("robin", "guest")}; print(out["endings"], sp["guest"]["examples"][:30], [r["mean_row_length"] for k, r in out.items() if k != "endings"])
json.dump(out, open(os.path.join(H, "out/controls2.json"), "w"), indent=0)
