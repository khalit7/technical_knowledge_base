"""magpie_run.py: lesson 8's pipeline on magpie (CPU, 8 threads, nice 15): the same code and rules as GPT-2 small (circ.py).

  python magpie_run.py <seed>    seed 0, 1 or 2: behaviour (trained and untrained), discovery on half A, tests on half B, EAP
Prompts: the world's 200 indirect-object prompts (data.magpie_prompts); half A (discovery) and half B (test) fixed by
random.Random(80).shuffle. Mean ablation: each prompt's own mean over 20 ABC versions of it (the same sentence with IO, S1 and S2
replaced by three different names from the prompt's own name list); resample ablation: the value on the prompt's ABC twin.
Untrained magpie: step 0 of the same seed (the paired control).
Writes out/magpie_s<seed>.json."""
import json, os, random, sys, time
for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[_v] = "8"
import torch
torch.set_num_threads(8)
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from cm import CM
import data, circ
from graph import Graph
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)


def abc_variants(p, names, R, n):
    """n ABC versions of prompt p (the names at IO, S1, S2 replaced by three different names of its own list)."""
    pool = names["held"] if p["pool"] == "held" else names["train"]
    spaced = set(names["tid"].values()); out = []
    for _ in range(n):
        x, y, z = R.sample(pool, 3); ids = list(p["ids"])
        for pos, nm in ((p["IO"], x), (p["S1"], y), (p["S2"], z)):
            ids[pos] = names["tid"][nm] if p["ids"][pos] in spaced else names["bare"][nm]
        out.append(ids)
    return out


def task(m, P, names, seed=0):
    R = random.Random(900 + seed); cache = {}
    def mean_z(idx, b):
        zs = []
        for i in idx:
            v = torch.tensor(abc_variants(P[i], names, R, 20), device=m.dev)
            with torch.no_grad(): zs.append(m.run(v, keep=("z",))["z"].mean(1))   # [L, T, H, E]
        return torch.stack(zs, 1)
    return circ.Task(m, P, mean_z)


def sub(P, idx): return [P[i] for i in idx]


def main(seed):
    t0 = time.time()
    P, names = data.magpie_prompts()
    from tokenizers import Tokenizer
    T_ = Tokenizer.from_file(os.path.join(HERE, "..", "..", "..", "src", "world", "magpie", "tokenizer.json"))
    names["bare"] = {n: (T_.encode(n).ids[0] if len(T_.encode(n).ids) == 1 else None) for n in names["train"] + names["held"]}
    idx = list(range(200)); random.Random(80).shuffle(idx); A, Bh = sorted(idx[:100]), sorted(idx[100:])
    out = dict(seed=seed, half_A=A, half_B=Bh)
    m = CM.magpie(seed, dev="cpu"); mu = CM.magpie(seed, step=0, dev="cpu"); out["step"] = m.step
    # behaviour, trained and untrained, all 200
    for tag, mm in (("trained", m), ("untrained", mu)):
        b = task(mm, P, names, seed).behaviour()
        out[f"beh_{tag}"] = dict(ld=b[:, 0].tolist(), p_io=b[:, 1].tolist(), top=b[:, 3].tolist())
    print("behaviour", time.time() - t0, flush=True)
    # discovery on half A
    TA = task(m, sub(P, A), names, seed)
    D = circ.discover(TA, log=lambda *a: print(*a, flush=True)); out["discover"] = D
    print("discover", time.time() - t0, flush=True)
    # tests on half B
    TB = task(m, sub(P, Bh), names, seed); hh = circ.hh
    classes = {c: hh(D[c]) for c in circ.CPOS if D[c]}
    keep = circ.circuit(classes); o = {}
    o["F_M"] = TB.F_ko().tolist()
    # probability beside the logit difference (review v1): mean P(IO) of the model, the circuit alone and the model without its name movers
    o["P_M"] = TB.F_ko_p()[:, 1].tolist(); o["P_C_mean"] = TB.F_ko_p(keep=keep)[:, 1].tolist()
    if classes.get("name mover"): o["P_noNM_mean"] = TB.F_ko_p(remove={h: "all" for h in classes["name mover"]})[:, 1].tolist()
    for kind in ("mean", "zero", "resample"):
        o[f"F_C_{kind}"] = TB.F_ko(keep=keep, kind=kind).tolist()
        o[f"F_empty_{kind}"] = TB.F_ko(keep={}, kind=kind).tolist()
        if classes.get("name mover"): o[f"F_noNM_{kind}"] = TB.F_ko(remove={h: "all" for h in classes["name mover"]}, kind=kind).tolist()
    R = random.Random(700 + seed); allh = [(l, h) for l in range(m.L) for h in range(m.H)]
    flat = [(h, circ.CPOS[c]) for c, hs in classes.items() for h in hs]
    o["F_random"] = []
    for _ in range(20):
        rh = R.sample(allh, len(flat)); kp = {x: w for (h, w), x in zip(flat, rh)}
        o["F_random"].append(TB.F_ko(keep=kp).mean().item())
    # each class removed (in the model, every position) against random sets of the same size
    o["class_ko"] = {}
    for c, hs in classes.items():
        rnd = [TB.F_ko(remove={h: "all" for h in R.sample([x for x in allh if x not in hs], len(hs))}).mean().item() for _ in range(20)]
        o["class_ko"][c] = dict(F=TB.F_ko(remove={h: "all" for h in hs}).mean().item(), random=rnd,
                                F_C_minus=TB.F_ko(keep={h: w for h, w in keep.items() if h not in hs}).mean().item())
    # completeness with random subsets of the circuit
    o["complete_random"] = []
    for _ in range(10):
        K = [h for h in keep if R.random() < 0.5]
        o["complete_random"].append(dict(FC=TB.F_ko(keep={h: w for h, w in keep.items() if h not in K}).mean().item(),
                                         FM=TB.F_ko(remove={h: "all" for h in K}).mean().item(), K=[list(k) for k in K]))
    # the discovery chain's single-head effects, re-measured on half B (held out)
    r, base = TB.path_patch_all("logits"); o["direct_B"] = circ.pct(r, base)
    if classes.get("name mover"):
        r, b2 = TB.path_patch_all("logits", remove={h: "all" for h in classes["name mover"]})
        o["direct_after_ko_B"] = circ.pct(r, b2); o["F_after_ko_B"] = b2.mean().item()
    o["attention_B"] = {f"{a}>{c}": v.tolist() for (a, c), v in TB.attention([("END", "IO"), ("END", "S1"), ("END", "S2"), ("S2", "S1"), ("S2", "S1p1")]).items()}
    out["test"] = o
    print("test", time.time() - t0, flush=True)
    # EAP on half B: node scores (largest |edge score| touching each head)
    G = Graph(m); pad = max(len(p["ids"]) for p in sub(P, Bh))
    tok = torch.tensor([p["ids"] + [0] * (pad - len(p["ids"])) for p in sub(P, Bh)])
    abc = torch.tensor([p["ids_abc"] + [0] * (pad - len(p["ids"])) for p in sub(P, Bh)])
    end = torch.tensor([p["END"] for p in sub(P, Bh)]); io = torch.tensor([p["io_tok"] for p in sub(P, Bh)]); st = torch.tensor([p["s_tok"] for p in sub(P, Bh)])
    sc, ld = G.eap(tok, abc, end, io, st)
    out["eap"] = dict(ld=ld, node={f"{l}.{h}": max(sc[:, G.s_head(l, h)].abs().max().item(),
                                                    sc[[G.r_attn(l, j * m.H + h) for j in range(3)]].abs().max().item())
                                   for l in range(m.L) for h in range(m.H)},
                      top_edges=[(G.sender_name(int(s_)), G.receiver_name(int(r_)), float(sc[r_, s_]))
                                 for r_, s_ in zip(*[t.tolist() for t in torch.nonzero(sc.abs() >= sc.abs().flatten().topk(40).values[-1], as_tuple=True)])])
    out["seconds"] = time.time() - t0
    json.dump(out, open(os.path.join(OUT, f"magpie_s{seed}.json"), "w"), indent=1); print("done", out["seconds"])


if __name__ == "__main__":
    main(int(sys.argv[1]))
