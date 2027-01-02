"""gpt2_run.py: lesson 8 on GPT-2 small (card 0 under lock bench, owner it-l8; each stage well under 25 minutes).

  python gpt2_run.py behaviour     mean LD, P(IO), share IO > S on 10,000 prompts (seed 100) and on the draws
  python gpt2_run.py discover      draw A (seed 1, 500 prompts): the path-patching chain that finds each class (our rules below)
  python gpt2_run.py probs         (review v1) draws 11..15: LD and P(IO) for every circuit and knock-out the page concludes from,
                                   and completeness across draws (K empty, Wang et al.'s four greedy sets, our best, random halves)
  python gpt2_run.py evaluate      draws B1..B5 (seeds 11..15, 500 each): the paper's circuit and ours, faithfulness, controls,
                                   ablation types, name movers knocked out (backup heads), completeness, minimality, class effects
Rules fixed before the run (PROGRESS.md): a head joins a class when its path-patching effect is at least 5% of the model's LD in
the class's direction; backup name movers: heads outside every class whose direct effect rises by at least 2% of LD once the
name movers are knocked out (the paper's threshold). Duplicate-token and induction heads are told apart by attention from S2:
to S1 (duplicate token) or to S1+1 (induction).
Outputs: ~/kb_data/interp/l8/gpt2/*.pt (per-prompt tensors), out/gpt2_*.json (small summaries the page reads)."""
import json, os, random, sys, time
for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[_v] = "8"
import torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from cm import CM, GPT2_SHA
import data, circ
BIG = os.path.expanduser("~/kb_data/interp/l8/gpt2"); os.makedirs(BIG, exist_ok=True)
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
dev = "cuda" if torch.cuda.is_available() else "cpu"
torch.manual_seed(0)

# the paper's circuit (Wang et al. Figure 2 and their released code), heads counted from 0 as in the paper, with the positions
# each class is kept at
PAPER = {"name mover": [(9, 9), (10, 0), (9, 6)],
         "backup name mover": [(10, 10), (10, 6), (10, 2), (10, 1), (11, 2), (9, 7), (9, 0), (11, 9)],
         "negative name mover": [(10, 7), (11, 10)],
         "s-inhibition": [(7, 3), (7, 9), (8, 6), (8, 10)],
         "induction": [(5, 5), (5, 8), (5, 9), (6, 9)],
         "duplicate token": [(0, 1), (0, 10), (3, 0)],
         "previous token": [(2, 2), (4, 11)]}
CPOS = circ.CPOS
# the paper's minimality sets (Appendix K, Figure 20): v -> K u {v}
BNM_ALL = PAPER["name mover"] + PAPER["backup name mover"]
MIN_SETS = {(9, 9): [(9, 9)], (10, 0): [(9, 9), (10, 0)], (9, 6): [(9, 9), (10, 0), (9, 6)], (10, 7): [(11, 10), (10, 7)],
            (11, 10): [(11, 10), (10, 7)], **{v: [(7, 9), (8, 10), (8, 6), (7, 3)] for v in PAPER["s-inhibition"]},
            (5, 5): [(5, 9), (5, 5), (6, 9), (5, 8)], (5, 9): [(11, 10), (10, 7), (5, 9)], (6, 9): [(5, 9), (5, 5), (6, 9), (5, 8)],
            (5, 8): [(11, 10), (10, 7), (5, 8)], **{v: [(0, 1), (0, 10), (3, 0)] for v in PAPER["duplicate token"]},
            (4, 11): [(4, 11), (2, 2)], (2, 2): [(4, 11), (2, 2)]}
# backup name movers: "all previous NMs and backup NMs" (in the table's order) or "all name movers and negative heads"
_order = [(11, 2), (10, 6), (10, 10), (10, 2), (9, 7), (10, 1)]
for i, v in enumerate(_order):
    MIN_SETS[v] = PAPER["name mover"] + _order[:i + 1]
for v in [(11, 9), (9, 0)]: MIN_SETS[v] = PAPER["name mover"] + PAPER["negative name mover"] + [v]
PAPER_MIN = {(9, 9): (2.26, 2.62), (10, 0): (1.91, 2.26), (9, 6): (2.11, 1.91), (10, 7): (4.07, 3.13), (11, 10): (4.07, 3.27),
             (8, 10): (0.24, 1.01), (7, 9): (0.24, 0.92), (8, 6): (0.24, 0.86), (7, 3): (0.24, 0.43), (5, 5): (0.97, 2.12),
             (5, 9): (3.33, 4.07), (6, 9): (0.97, 1.46), (5, 8): (3.83, 4.07), (0, 1): (0.60, 1.90), (0, 10): (0.60, 1.66),
             (3, 0): (0.60, 1.05), (4, 11): (1.31, 2.28), (2, 2): (1.31, 1.75), (11, 2): (0.95, 1.37), (10, 6): (1.65, 1.88),
             (10, 10): (1.88, 2.11), (10, 2): (1.49, 1.65), (9, 7): (0.81, 0.95), (10, 1): (1.37, 1.49), (11, 9): (0.41, 0.45),
             (9, 0): (0.41, 0.45)}


circuit = circ.circuit


def setup():
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained("openai-community/gpt2", revision=GPT2_SHA, local_files_only=True)
    m = CM.gpt2(dev); g = data.GPT2IOI(tok)
    abc_means = circ.make_means_by_template(m, g.draw(3000, 999), dev)   # a separate ABC draw, per template
    def mean_z(idx, b, P=None): return None
    return m, g, abc_means


def task(m, prompts, abc_means):
    def mean_z(idx, b):
        return torch.stack([abc_means[prompts[i]["t"]] for i in idx], 1)   # [L, B, T, H, E]
    return circ.Task(m, prompts, mean_z)


def L(x): return [float(v) for v in x]


def behaviour():
    m, g, am = setup(); res = {}
    t0 = time.time()
    T = task(m, g.draw(10000, 100), am); b = T.behaviour()
    res["n10000"] = dict(ld=b[:, 0].mean().item(), p_io=b[:, 1].mean().item(), p_s=b[:, 2].mean().item(), io_over_s=(b[:, 0] > 0).double().mean().item(),
                         io_top=b[:, 3].mean().item(), ld_sd=b[:, 0].std().item())
    # by template and order
    P = T.P
    res["by_order"] = {o: float(b[[i for i, p in enumerate(P) if p["order"] == o], 0].mean()) for o in ("ABBA", "BABA")}
    res["by_template"] = {str(t): float(b[[i for i, p in enumerate(P) if p["t"] == t], 0].mean()) for t in range(15)}
    for sd in [1, 11, 12, 13, 14, 15]:
        Tb = task(m, g.draw(500, sd), am); bb = Tb.behaviour()
        res[f"draw{sd}"] = dict(ld=bb[:, 0].mean().item(), p_io=bb[:, 1].mean().item(), io_over_s=(bb[:, 0] > 0).double().mean().item())
    res["examples"] = [dict(text=p["text"], abc=p["abc"], io=p["io"], s=p["s"], ld=float(b[i, 0]), p_io=float(b[i, 1])) for i, p in enumerate(P[:8])]
    res["names"] = len(g.names); res["templates"] = len(g.templates); res["seconds"] = time.time() - t0
    json.dump(res, open(os.path.join(OUT, "gpt2_behaviour.json"), "w"), indent=1); print(json.dumps({k: v for k, v in res.items() if k != "by_template"}, indent=1))


def discover():
    m, g, am = setup(); t0 = time.time()
    T = task(m, g.draw(500, 1), am)
    out = circ.discover(T, log=lambda *a: print(*a, flush=True)); out["seconds"] = time.time() - t0
    json.dump(out, open(os.path.join(OUT, "gpt2_discover.json"), "w"), indent=1)


def evaluate(which):
    m, g, am = setup(); t0 = time.time()
    D = json.load(open(os.path.join(OUT, "gpt2_discover.json")))
    hh = circ.hh
    OURS = {c: hh(D[c]) for c in PAPER}
    R = random.Random(5)
    allh = [(l, h) for l in range(12) for h in range(12)]
    out = json.load(open(os.path.join(OUT, "gpt2_evaluate.json"))) if os.path.exists(os.path.join(OUT, "gpt2_evaluate.json")) else {}
    for sd in which:
        P = g.draw(500, sd); T = task(m, P, am); o = {}
        FM = T.F_ko(); o["F_M"] = FM.mean().item()
        keepP, keepO = circuit(PAPER), circuit(OURS)
        for kind in ("mean", "zero", "resample"):
            o[f"F_C_paper_{kind}"] = T.F_ko(keep=keepP, kind=kind).mean().item()
            o[f"F_empty_{kind}"] = T.F_ko(keep={}, kind=kind).mean().item()
            o[f"F_noNM_{kind}"] = T.F_ko(remove={h: "all" for h in PAPER["name mover"]}, kind=kind).mean().item()
        o["F_C_ours"] = T.F_ko(keep=keepO).mean().item()
        # the naive circuit: the three-step story alone, without the negative and backup name movers
        naive = {c: PAPER[c] for c in PAPER if c not in ("negative name mover", "backup name mover")}
        o["F_C_naive"] = T.F_ko(keep=circuit(naive)).mean().item()
        # control: 26 random heads, each given the positions of one of the paper's 26 nodes
        flat = [(h, CPOS[c]) for c, hs in PAPER.items() for h in hs]
        o["F_random26"] = []
        for _ in range(10):
            rh = R.sample(allh, 26); keep = {}
            for (h, w), x in zip(flat, rh): keep[x] = w
            o["F_random26"].append(T.F_ko(keep=keep).mean().item())
        # each class's heads all knocked out together (in the model), and path patching of the class (paper order)
        o["F_M_minus_class"] = {c: T.F_ko(remove={h: "all" for h in PAPER[c]}).mean().item() for c in PAPER}
        o["F_C_minus_class"] = {c: T.F_ko(keep={h: w for h, w in keepP.items() if h not in PAPER[c]}).mean().item() for c in PAPER}
        # completeness: random subsets of C
        cheads = list(keepP)
        o["complete_random"] = []
        for _ in range(10):
            K = [h for h in cheads if R.random() < 0.5]
            o["complete_random"].append(dict(K=[list(k) for k in K], FC=T.F_ko(keep={h: w for h, w in keepP.items() if h not in K}).mean().item(),
                                             FM=T.F_ko(remove={h: "all" for h in K}).mean().item()))
        # minimality with the paper's sets
        o["minimality"] = {}
        for v, Kv in MIN_SETS.items():
            K = [x for x in Kv if x != v]
            a = T.F_ko(keep={h: w for h, w in keepP.items() if h not in Kv}).mean().item()
            b_ = T.F_ko(keep={h: w for h, w in keepP.items() if h not in K}).mean().item()
            o["minimality"][f"{v[0]}.{v[1]}"] = dict(with_v=a, without_v=b_, score=abs(a - b_))
        # name movers knocked out: direct effect of every head before and after
        r0, b0 = T.path_patch_all("logits"); r1, b1 = T.path_patch_all("logits", remove={h: "all" for h in PAPER["name mover"]})
        o["direct_before"] = {f"{l}.{h}": (v.mean().item() - b0.mean().item()) for (l, h), v in r0.items()}
        o["direct_after"] = {f"{l}.{h}": (v.mean().item() - b1.mean().item()) for (l, h), v in r1.items()}
        o["F_after_nm_ko"] = b1.mean().item()
        # each class's heads path-patched together, along the path the paper names (share of the unpatched LD)
        NMr = [(l, h, "q", "END") for (l, h) in PAPER["name mover"]]
        Fb = b0.mean().item(); o["class_path"] = {}
        for c, rec in (("name mover", "logits"), ("negative name mover", "logits"), ("backup name mover", "logits"),
                       ("s-inhibition", NMr), ("induction", [(l, h, "v", "S2") for (l, h) in PAPER["s-inhibition"]]),
                       ("duplicate token", [(l, h, "v", "S2") for (l, h) in PAPER["s-inhibition"]]),
                       ("previous token", [(l, h, "k", "S1p1") for (l, h) in PAPER["induction"]])):
            g_ = tuple(PAPER[c]); rr, bb = T.path_patch_all(rec, senders=[g_])
            o["class_path"][c] = (rr[g_].mean().item() - bb.mean().item()) / bb.mean().item()
        o["copy"] = T.copy_score(PAPER["name mover"] + PAPER["negative name mover"] + PAPER["backup name mover"])
        o["copy_neg"] = T.copy_score(PAPER["negative name mover"], sign=-1)
        att = T.attention([("END", "IO"), ("END", "S1"), ("END", "S2"), ("S2", "S1"), ("S2", "S1p1")])
        o["attention"] = {f"{a}>{c}": v.tolist() for (a, c), v in att.items()}
        import statistics
        o["random_heads_copy"] = statistics.mean(T.copy_score(R.sample(allh, 12)).values())
        out[f"draw{sd}"] = o; print(sd, {k: v for k, v in o.items() if isinstance(v, float)}, flush=True)
        json.dump(out, open(os.path.join(OUT, "gpt2_evaluate.json"), "w"), indent=1)
    print("seconds", time.time() - t0)


def greedy(search=11, test=12, restarts=10, steps=8, k=10):
    """Wang et al. Appendix M, Algorithm 3 (k = 10 for the full circuit): grow K one node at a time, each time taking, among k
    random nodes of C not yet in K, the one that changes F(C without K) most; record |F(C\\K) - F(M\\K)| for every K met.
    Searched on one draw, every set found then re-measured on another (held out)."""
    m, g, am = setup(); t0 = time.time(); R = random.Random(33)
    TS, TT = task(m, g.draw(500, search), am), task(m, g.draw(500, test), am)
    keepP = circuit(PAPER); C = list(keepP)
    FC = lambda T, K: T.F_ko(keep={h: w for h, w in keepP.items() if h not in K}).mean().item()
    FM = lambda T, K: T.F_ko(remove={h: "all" for h in K}).mean().item()
    found = []
    for rs in range(restarts):
        K = []; cur = FC(TS, K)
        for st in range(steps):
            V = R.sample([h for h in C if h not in K], min(k, len(C) - len(K)))
            best = max(V, key=lambda v: abs(FC(TS, K + [v]) - cur)); K = K + [best]; cur = FC(TS, K)
            found.append(dict(restart=rs, K=[list(x) for x in K], FC=cur, FM=FM(TS, K)))
        print(rs, time.time() - t0, flush=True)
    for f in found: f["inc"] = abs(f["FC"] - f["FM"])
    found.sort(key=lambda f: -f["inc"])
    for f in found[:10]:
        f["FC_test"] = FC(TT, [tuple(x) for x in f["K"]]); f["FM_test"] = FM(TT, [tuple(x) for x in f["K"]]); f["inc_test"] = abs(f["FC_test"] - f["FM_test"])
    # the paper's own four greedy sets (Figure 22), measured on the test draw
    paper_sets = [[(9, 9), (9, 6), (5, 8), (5, 5), (2, 2)], [(9, 9), (11, 10), (10, 7), (8, 6), (5, 8), (4, 11)],
                  [(10, 7), (5, 5), (2, 2), (4, 11)], [(9, 9), (11, 10), (10, 7), (11, 2), (3, 0), (5, 8), (2, 2)]]
    ps = [dict(K=[list(x) for x in K], FC=FC(TT, K), FM=FM(TT, K)) for K in paper_sets]
    for p_ in ps: p_["inc"] = abs(p_["FC"] - p_["FM"])
    json.dump(dict(found=found, paper_sets=ps, F_M_search=TS.F_ko().mean().item(), F_M_test=TT.F_ko().mean().item(), seconds=time.time() - t0),
              open(os.path.join(OUT, "gpt2_greedy.json"), "w"), indent=1)


NAIVE13 = {"name mover": PAPER["name mover"], "s-inhibition": PAPER["s-inhibition"], "induction": [(5, 5), (6, 9)],
           "duplicate token": [(0, 1), (3, 0)], "previous token": PAPER["previous token"]}
# Wang et al. section 4.3: "two Induction Heads, two Duplicate Token Heads"; which two is not said: we take the two of each class
# with the largest effects in our round 3 (page 6.6, 7.10 and 4.1, 1.2)
GREEDY_SETS = [[(9, 9), (9, 6), (5, 8), (5, 5), (2, 2)], [(9, 9), (11, 10), (10, 7), (8, 6), (5, 8), (4, 11)],
               [(10, 7), (5, 5), (2, 2), (4, 11)], [(9, 9), (11, 10), (10, 7), (11, 2), (3, 0), (5, 8), (2, 2)]]


def probs(which=(11, 12, 13, 14, 15)):
    m, g, am = setup(); t0 = time.time()
    D = json.load(open(os.path.join(OUT, "gpt2_discover.json"))); OURS = {c: circ.hh(D[c]) for c in PAPER}
    GR = json.load(open(os.path.join(OUT, "gpt2_greedy.json"))); best = max(GR["found"][:10], key=lambda f: f.get("inc_test", 0))
    sets = [[tuple(x) for x in K] for K in GREEDY_SETS] + [[tuple(x) for x in best["K"]]]
    keepP = circuit(PAPER); naive16 = {c: PAPER[c] for c in PAPER if c not in ("negative name mover", "backup name mover")}
    R = random.Random(55); allh = [(l, h) for l in range(12) for h in range(12)]; flat = [(h, CPOS[c]) for c, hs in PAPER.items() for h in hs]
    out = {}
    for sd in which:
        T = task(m, g.draw(500, sd), am); o = {}
        def both(**kw): x = T.F_ko_p(**kw); return [x[:, 0].mean().item(), x[:, 1].mean().item()]
        o["M"] = both()
        for kind in ("mean", "zero", "resample"): o[f"C_paper_{kind}"] = both(keep=keepP, kind=kind)
        o["C_ours"] = both(keep=circuit(OURS)); o["C_naive16"] = both(keep=circuit(naive16)); o["C_naive13"] = both(keep=circuit(NAIVE13))
        o["empty"] = both(keep={}); o["noNM"] = both(remove={h: "all" for h in PAPER["name mover"]})
        o["random26"] = []
        for _ in range(10):
            rh = R.sample(allh, 26); o["random26"].append(both(keep={x: w for (h, w), x in zip(flat, rh)}))
        # completeness on this draw: K = empty, the five sets, 10 random halves
        inc = lambda K: abs(T.F_ko(keep={h: w for h, w in keepP.items() if h not in K}).mean().item() - T.F_ko(remove={h: "all" for h in K}).mean().item()) if K else abs(o["C_paper_mean"][0] - o["M"][0])
        o["inc_empty"] = inc([]); o["inc_sets"] = [inc(K) for K in sets]
        o["inc_random"] = [inc([h for h in keepP if R.random() < 0.5]) for _ in range(10)]
        out[f"draw{sd}"] = o; print(sd, round(time.time() - t0), o["M"], o["noNM"], o["C_paper_mean"], o["inc_empty"], [round(x, 2) for x in o["inc_sets"]], round(max(o["inc_random"]), 2), flush=True)
        json.dump(out, open(os.path.join(OUT, "gpt2_probs.json"), "w"), indent=1)


def probs_pts(which=(11, 12, 13, 14, 15)):
    """review v3: the plotted pairs (F(C \\ K), F(M \\ K)) for the same random halves and sets as probs(). Replays probs()'s
    Random(55) stream (10 samples of 26 heads, then the halves), so the halves are the same ones; each pair is checked against
    probs()'s saved score."""
    m, g, am = setup(); t0 = time.time()
    GR = json.load(open(os.path.join(OUT, "gpt2_greedy.json"))); best = max(GR["found"][:10], key=lambda f: f.get("inc_test", 0))
    sets = [[tuple(x) for x in K] for K in GREEDY_SETS] + [[tuple(x) for x in best["K"]]]
    keepP = circuit(PAPER); PR = json.load(open(os.path.join(OUT, "gpt2_probs.json")))
    R = random.Random(55); allh = [(l, h) for l in range(12) for h in range(12)]
    out = {}
    for sd in which:
        T = task(m, g.draw(500, sd), am); o = {}
        for _ in range(10): R.sample(allh, 26)
        pair = lambda K: [T.F_ko(keep={h: w for h, w in keepP.items() if h not in K}).mean().item(), T.F_ko(remove={h: "all" for h in K}).mean().item()]
        o["sets"] = [pair(K) for K in sets]
        o["random"] = [pair([h for h in keepP if R.random() < 0.5]) for _ in range(10)]
        saved = PR[f"draw{sd}"]["inc_random"]
        o["max_check_err"] = max(abs(abs(a_ - b_) - s_) for (a_, b_), s_ in zip(o["random"], saved))
        out[f"draw{sd}"] = o; print(sd, round(time.time() - t0), "check err", o["max_check_err"], flush=True)
        json.dump(out, open(os.path.join(OUT, "gpt2_probs_pts.json"), "w"), indent=1)


if __name__ == "__main__":
    a = sys.argv[1]
    if a == "behaviour": behaviour()
    elif a == "probs_pts": probs_pts()
    elif a == "discover": discover()
    elif a == "greedy": greedy()
    elif a == "probs": probs()
    elif a == "evaluate": evaluate([int(x) for x in sys.argv[2:]] or [11, 12, 13, 14, 15])
