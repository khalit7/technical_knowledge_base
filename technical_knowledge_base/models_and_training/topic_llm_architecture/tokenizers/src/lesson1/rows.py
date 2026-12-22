"""rows.py: which rows of a trained embedding table lie close together, and how often "king - man + woman" really gives queen.
Two tables: robin's (4,096 tokens, width 512) and the guest's, Qwen2.5-0.5B-Instruct (width 896). -> out/rows.json
sh ../../../src/lesson0/gpu1.sh arch-l1 <llm_training venv>/bin/python rows.py    (seconds; float32)"""
import json, os, sys, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world")); sys.path.insert(0, H)
import common as C
from lists import GROUPS, PAIRS
torch.set_grad_enabled(False); torch.set_num_threads(4)
N, REV = "Qwen/Qwen2.5-0.5B-Instruct", "7ae557604adf67be50417f59c2c2f167def9a775"
norm = lambda s: s.strip().lower()
class Table:
    def __init__(s, name):
        s.name = name
        if name == "robin":
            s.E = C.load("robin-base").wte.weight.float()[:4096]; s.enc = C.encode; s.dec = lambda i: C.tokenizer().decode([int(i)])
        else:
            from transformers import AutoModelForCausalLM, AutoTokenizer
            tk = AutoTokenizer.from_pretrained(N, revision=REV); m = AutoModelForCausalLM.from_pretrained(N, revision=REV, dtype=torch.float32)
            s.E = m.model.embed_tokens.weight.cuda()[:len(tk)]; s.enc = lambda t: tk(t).input_ids; s.dec = lambda i: tk.decode([int(i)])
        s.U = s.E / s.E.norm(dim=-1, keepdim=True).clamp_min(1e-6); s.names = [norm(s.dec(i)) for i in range(len(s.E))]
        s.same = {}
        for i, n in enumerate(s.names): s.same.setdefault(n, []).append(i)
    def id(s, w):
        t = s.enc(" " + w); return t[0] if len(t) == 1 else None
    def top(s, v, k=6, ban=()):
        z = s.U @ (v / v.norm()); z[list(ban)] = -9; q = z.topk(k); return [[s.dec(i), round(float(x), 3), int(i)] for x, i in zip(*q)]
out = {}
for name in ("robin", "guest"):
    T = Table(name); o = out[name] = dict(rows=len(T.E), width=T.E.shape[1])
    # typical closeness of two rows picked at random
    g = torch.Generator(device="cuda").manual_seed(0); i, j = (torch.randint(257 if name == "robin" else 0, len(T.E), (200000,), generator=g, device="cuda") for _ in range(2)); r = (T.U[i] * T.U[j]).sum(-1)
    o["random_pair"] = dict(mean=float(r.mean()), p99=float(r.quantile(.99)))
    # groups: is a word's closest partner, among all listed words, in its own group?
    L = [(w, k, T.id(w)) for k, v in GROUPS.items() for w in v if T.id(w) is not None]; ids = torch.tensor([x[2] for x in L]); S = T.U[ids] @ T.U[ids].T; S.fill_diagonal_(-9)
    k = [x[1] for x in L]; hit = [k[int(S[a].argmax())] == k[a] for a in range(len(L))]
    same = torch.tensor([[a != b and k[a] == k[b] for b in range(len(L))] for a in range(len(L))], device=S.device); diff = torch.tensor([[k[a] != k[b] for b in range(len(L))] for a in range(len(L))], device=S.device)
    o["groups"] = dict(words=len(L), hits=sum(hit), chance=float(same.float().sum(1).mean() / (len(L) - 1)), mean_same=float(S[same].mean()), mean_diff=float(S[diff].mean()), misses=[[L[a][0], L[int(S[a].argmax())][0]] for a in range(len(L)) if not hit[a]], left_out=[w for v in GROUPS.values() for w in v if T.id(w) is None])
    # closest rows of the whole table, as they come, and without other spellings of the word itself
    o["near"] = {}; first_spelling = 0
    for w, _, i in L:
        a = T.top(T.U[i], 8, [i]); b = T.top(T.U[i], 5, T.same[w]); first_spelling += norm(a[0][0]) == w; o["near"][w] = dict(raw=a, other=b)
    o["first_is_spelling"] = [first_spelling, len(L)]
    # analogies
    o["analogy"] = {}; tot = dict(n=0, raw=0, raw_is_c=0, raw_is_input=0, excl=0, excl_all=0, only_c=0, only_b=0); rows = []
    for rel, P in PAIRS.items():
        P = [(a, b) for a, b in P if T.id(a) is not None and T.id(b) is not None]; q = dict.fromkeys(tot, 0); q["pairs"] = len(P)
        for a, b in P:
            for c, d in P:
                if (a, b) == (c, d) or d in (a, b, c): continue
                ia, ib, ic = T.id(a), T.id(b), T.id(c); dl = d.lower(); v = T.U[ib] - T.U[ia] + T.U[ic]; ban1 = [ia, ib, ic]; ban2 = sum((T.same[x.lower()] for x in (a, b, c)), [])
                raw = T.top(v, 1)[0]; e1 = T.top(v, 1, ban1)[0]; e2 = T.top(v, 1, ban2)[0]; oc = T.top(T.U[ic], 1, ban2)[0]; ob = T.top(T.U[ib], 1, ban2)[0]; f = lambda x: norm(x[0]) == dl
                q["n"] += 1; q["raw"] += f(raw); q["raw_is_c"] += raw[2] == ic; q["raw_is_input"] += raw[2] in ban1; q["excl"] += f(e1); q["excl_all"] += f(e2); q["only_c"] += f(oc); q["only_b"] += f(ob)
                rows.append([rel, a, b, c, d, raw[0], e2[0], oc[0]])
        o["analogy"][rel] = q
        for x in tot: tot[x] += q[x]
    o["analogy_total"] = tot; o["analogy_rows"] = rows
    if T.id("king") and T.id("queen"):
        ia, ib, ic = (T.id(x) for x in ("man", "king", "woman")); v = T.U[ib] - T.U[ia] + T.U[ic]; o["king"] = dict(raw=T.top(v, 8), king_queen=float(T.U[ib] @ T.U[T.id("queen")]), near_king=T.top(T.U[ib], 8, [ib]))
    print(name, json.dumps({k: v for k, v in o.items() if k not in ("near", "analogy_rows")}, ensure_ascii=False)); print({w: [[x[0], x[1]] for x in v["raw"]] for w, v in list(o["near"].items())[::6]})
if "robin" in out:   # rows that no training token ever used
    import numpy as np
    cnt = np.load(os.path.expanduser("~/kb_data/llm_architecture/l1/robin_counts.npy")); E = C.load("robin-base").wte.weight.float(); U = E / E.norm(dim=-1, keepdim=True)
    z = torch.tensor([i for i in range(1, 4096) if cnt[i] == 0]); q = torch.tensor(np.argsort(-cnt[:4096])[:200].copy())
    f = lambda t: float((U[t] @ U[t].T)[~torch.eye(len(t), dtype=bool)].mean()); out["never"] = dict(n=len(z), cos_among=f(z), cos_common=f(q), norm_never=float(E[z].norm(dim=-1).median()), norm_all=float(E[1:4096].norm(dim=-1).median())); print(out["never"])
json.dump(out, open(os.path.join(H, "out/rows.json"), "w"), indent=0, ensure_ascii=False)
