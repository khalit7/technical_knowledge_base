"""mtb_guest.py: the MT-Bench guest of lesson 7's correction section, where people's labels exist for every item, so a
corrected rate can be checked against the truth. Writes out/mtb_guest.json.

Data: src/inputs/mtbench_votes.json (copied from lesson 6's page, llm_as_judge/src/inputs, built there by mk_data.py from
lmsys/mt_bench_human_judgments, split "human", CC BY 4.0, and the GPT-4 pairwise judgments released with it, split
"gpt4_pair": both orders, an order disagreement released as a tie).
Items: every human vote on a comparison involving GPT-3.5-turbo, human ties left out (so each item has a true win or
loss); the judge's verdict is GPT-4's both-orders verdict, a judge tie counted as "not a win". The gold slice is a
seeded random draw of m items (mulberry32 and a partial Fisher-Yates shuffle, as the old page's LJ.draw, so seed 1
reproduces its figure). Correction: analyse7.rogan_gladen (Lee et al. eq. 8). The same m labels used directly:
Wilson interval.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from analyse7 import rogan_gladen, wilson  # noqa: E402

D = json.load(open(os.path.join(HERE, "../inputs/mtbench_votes.json")))
K, V, M = D["keys"], D["votes"], D["models"]


def items(t):
    out = []
    for ki, h, w in V:
        k = K[ki]
        if k[2] != t and k[3] != t or h == 2 or k[4] < 0:
            continue
        me = 0 if k[2] == t else 1
        out.append((1 if h == me else 0, 1 if k[4] == me else 0, ki))
    return out


def rng(seed):
    a = [seed & 0xFFFFFFFF]

    def imul(x, y):
        return (x * y) & 0xFFFFFFFF

    def r():
        a[0] = (a[0] + 0x6D2B79F5) & 0xFFFFFFFF
        t = a[0]
        t = imul(t ^ (t >> 15), t | 1)
        t ^= (t + imul(t ^ (t >> 7), t | 61)) & 0xFFFFFFFF
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296
    return r


def draw(n, m, seed):
    r = rng(seed)
    a = list(range(n))
    for i in range(m):
        j = i + int(r() * (n - i))
        a[i], a[j] = a[j], a[i]
    return a[:m]


def calib(I, m, seed):
    g = draw(len(I), m, seed)
    tp = sum(1 for i in g if I[i][0] and I[i][1]); fn = sum(1 for i in g if I[i][0] and not I[i][1])
    fp = sum(1 for i in g if not I[i][0] and I[i][1]); tn = m - tp - fn - fp
    n = len(I)
    p = sum(x[1] for x in I) / n
    th = sum(x[0] for x in I) / n
    m1, m0 = tp + fn, fp + tn
    q1, q0 = tp / m1, tn / m0
    return {"n": n, "m": m, "tp": tp, "fn": fn, "fp": fp, "tn": tn, "q1": q1, "q0": q0, "p": p, "truth": th,
            "corrected": rogan_gladen(p, n, m0, m1, q0, q1), "labels_alone": wilson(sum(I[i][0] for i in g), m)}


out = {}
for name in ("gpt-3.5-turbo", "gpt-4"):
    I = items(M.index(name))
    c = calib(I, 100, 1)
    cover = sum(1 for s in range(1, 201) if (lambda C: C["corrected"]["lo"] <= C["truth"] <= C["corrected"]["hi"])(calib(I, 100, s)))
    w_c = sum(calib(I, 100, s)["corrected"]["hi"] - calib(I, 100, s)["corrected"]["lo"] for s in range(1, 201)) / 200
    w_h = sum(calib(I, 100, s)["labels_alone"]["hi"] - calib(I, 100, s)["labels_alone"]["lo"] for s in range(1, 201)) / 200
    c.update({"cover200": cover, "mean_width_corrected": w_c, "mean_width_labels": w_h})
    out[name] = c
    print(name, json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in c.items() if not isinstance(v, dict)}),
          {k: round(v, 4) for k, v in c["corrected"].items()}, {k: round(v, 4) for k, v in c["labels_alone"].items()})
json.dump(out, open(os.path.join(HERE, "out/mtb_guest.json"), "w"), indent=1)
