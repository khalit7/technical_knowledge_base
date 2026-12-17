"""pair_toy.py: the guest toy of Advanced A3 (kept from the page before the course rebuild, where it was an animation).
One illustrative preference pair, "How much do 12 pens cost?" ($8 right and long, $24 wrong and short), its tokens from the
Tulu 3 tokenizer and made-up reference probabilities; each token's log-probability is log sigma(theta) of its own parameter
(the two shared prefix tokens share one). Eight losses are scored at the start and trained 400 plain gradient steps, each with
its largest first step the same size. Also the Bradley-Terry fit of one illustrative ranking A > B > C > D.
  python3 pair_toy.py      (stdlib only; writes out/pair_toy.json)"""
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- 2. the preference pair
# Tokens of the two answers (Tulu 3 tokenizer, inputs/example_tokens.json; the rejected answer tokenized the same way).
# Reference log-probabilities per token are ILLUSTRATIVE, chosen so that the shorter wrong answer has the higher
# summed log-probability (the length effect SimPO and length-normalised DPO target).
CH = ["12", " pens", " is", " ", "4", " groups", " of", " ", "3", ",", " so", " ", "4", " ×", " $", "2", " =", " $", "8", ".", "<eos>"]
CH_P = [0.55, 0.92, 0.70, 0.80, 0.45, 0.60, 0.95, 0.90, 0.85, 0.75, 0.80, 0.85, 0.80, 0.55, 0.85, 0.95, 0.90, 0.95, 0.70, 0.85, 0.90]
RJ = ["12", " pens", " cost", " ", "12", " ×", " $", "2", " =", " $", "24", ".", "<eos>"]
RJ_P = [0.55, 0.92, 0.60, 0.80, 0.50, 0.70, 0.85, 0.90, 0.92, 0.95, 0.80, 0.85, 0.90]
SHARED = 2  # "12", " pens": same tokens in the same context, so the same parameters

METHODS = {
    "rm":    {"beta": None},
    "dpo":   {"beta": 0.1},
    "cdpo":  {"beta": 0.1, "eps": 0.1},
    "ipo":   {"tau": 0.1},
    "lndpo": {"beta": 5.0},
    "simpo": {"beta": 2.0, "gamma": 1.0},
    "orpo":  {"lam": 0.1},
    "kto":   {"beta": 0.1, "lD": 1.0, "lU": 1.0},
}

sig = lambda x: 1 / (1 + math.exp(-x))
logit = lambda p: math.log(p / (1 - p))


def logsig(x):
    return -math.log1p(math.exp(-x)) if x > -30 else x


def evaluate(m, th_c, th_r, ref_c, ref_r, rm):
    """Loss and the push -dL/d(log p of each token) for chosen and rejected tokens (shared tokens get both)."""
    P = METHODS[m]
    lc = [logsig(t) for t in th_c]
    lr = [logsig(t) for t in th_r]
    Sc, Sr = sum(lc), sum(lr)
    nc, nr = len(lc), len(lr)
    Dc, Dr = Sc - sum(ref_c), Sr - sum(ref_r)
    o = {"Sc": Sc, "Sr": Sr, "Dc": Dc, "Dr": Dr}
    gc = gr = 0.0  # push on each chosen / rejected token log-prob (same for every token of an answer)
    if m == "rm":
        h = rm[0] - rm[1]
        o.update(score_c=rm[0], score_r=rm[1], margin=h, loss=-logsig(h))
        o["grm"] = sig(-h)
    elif m == "dpo":
        b = P["beta"]; h = b * (Dc - Dr)
        o.update(score_c=b * Dc, score_r=b * Dr, margin=h, loss=-logsig(h))
        gc, gr = b * sig(-h), -b * sig(-h)
    elif m == "cdpo":
        b, e = P["beta"], P["eps"]; h = b * (Dc - Dr)
        o.update(score_c=b * Dc, score_r=b * Dr, margin=h, loss=-(1 - e) * logsig(h) - e * logsig(-h))
        g = (1 - e) * sig(-h) - e * sig(h)
        gc, gr = b * g, -b * g
    elif m == "ipo":
        t = P["tau"]; h = Dc - Dr
        o.update(score_c=Dc, score_r=Dr, margin=h, loss=(h - 1 / (2 * t)) ** 2)
        g = -2 * (h - 1 / (2 * t))
        gc, gr = g, -g
    elif m == "lndpo":
        b = P["beta"]; h = b * (Dc / nc - Dr / nr)
        o.update(score_c=b * Dc / nc, score_r=b * Dr / nr, margin=h, loss=-logsig(h))
        gc, gr = b / nc * sig(-h), -b / nr * sig(-h)
    elif m == "simpo":
        b, g0 = P["beta"], P["gamma"]; h = b * Sc / nc - b * Sr / nr - g0
        o.update(score_c=b * Sc / nc, score_r=b * Sr / nr, margin=h, loss=-logsig(h))
        gc, gr = b / nc * sig(-h), -b / nr * sig(-h)
    elif m == "orpo":
        lam = P["lam"]; ac, ar = Sc / nc, Sr / nr
        Pc, Pr = math.exp(ac), math.exp(ar)
        oc, orr = ac - math.log(1 - Pc), ar - math.log(1 - Pr)
        z = oc - orr
        nll = -ac
        o.update(score_c=oc, score_r=orr, margin=z, loss=nll + lam * -logsig(z), nll=nll, Pc=Pc, Pr=Pr)
        gc = 1 / nc + lam * sig(-z) / (1 - Pc) / nc
        gr = -lam * sig(-z) / (1 - Pr) / nr
    elif m == "kto":
        b, lD, lU = P["beta"], P["lD"], P["lU"]
        z0 = max(0.0, (Dc + Dr) / 2)
        sD, sU = sig(b * (Dc - z0)), sig(b * (z0 - Dr))
        o.update(score_c=Dc, score_r=Dr, z0=z0, margin=Dc - Dr, loss=(lD - lD * sD) + (lU - lU * sU), vD=lD * sD, vU=lU * sU)
        gc, gr = lD * b * sD * (1 - sD), -lU * b * sU * (1 - sU)
    o["gc"], o["gr"] = gc, gr
    return o


def train(m, steps=400, lr=0.1):
    ref_c = [math.log(p) for p in CH_P]
    ref_r = [math.log(p) for p in RJ_P]
    # parameters: one logit per distinct token position; the shared prefix uses the chosen answer's
    th = [logit(p) for p in CH_P] + [logit(p) for p in RJ_P[SHARED:]]
    rm = [0.0, 0.0]
    if m == "rm":
        th = []
    nc = len(CH_P)
    traj = []
    for s in range(steps + 1):
        th_c = th[:nc] if th else [logit(p) for p in CH_P]
        th_r = (th[:SHARED] + th[nc:]) if th else [logit(p) for p in RJ_P]
        o = evaluate(m, th_c, th_r, ref_c, ref_r, rm)
        traj.append({"s": s, "Sc": o["Sc"], "Sr": o["Sr"], "margin": o["margin"], "loss": o["loss"],
                     "rmc": rm[0], "rmr": rm[1]})
        if s == steps:
            break
        # gradient of the loss w.r.t. parameters: dL/dtheta = -push * dlogp/dtheta = -push * (1 - p)
        if m == "rm":
            g = [-o["grm"], o["grm"]]
            params = rm
            off = len(th)
        else:
            g = []
            for i in range(len(th)):
                p = sig(th[i])
                if i < nc:
                    push = o["gc"] + (o["gr"] if i < SHARED else 0.0)
                else:
                    push = o["gr"]
                g.append(-push * (1 - p))
            params = th
            off = 0
        # plain gradient descent; the step size is set once, from the first step, so that the largest
        # parameter moves by `lr` on step 0 for every method: the losses' different scales (IPO's 10 against
        # DPO's 0.05) are factored out, and how each push grows or dies away afterwards is the loss's own shape.
        if s == 0:
            gmax = max(abs(x) for x in g) or 1.0
            rate = lr / gmax
        for i in range(len(params)):
            params[i] -= rate * g[i]
    return traj


def pair():
    ref_c = [math.log(p) for p in CH_P]
    ref_r = [math.log(p) for p in RJ_P]
    out = {"ch": CH, "chp": CH_P, "rj": RJ, "rjp": RJ_P, "shared": SHARED, "methods": METHODS, "first": {}, "train": {}}
    for m in METHODS:
        out["first"][m] = evaluate(m, [logit(p) for p in CH_P], [logit(p) for p in RJ_P], ref_c, ref_r, [0.0, 0.0])
        tr = train(m)
        out["train"][m] = {k: tr[k] for k in (0, 10, 25, 50, 100, 200, 400)}
    out["sumlog_c"], out["sumlog_r"] = sum(ref_c), sum(ref_r)
    return out


# ---------------------------------------------------------------- 3. the 3D stages


def bt_fit():
    pairs = [(w, l) for w in range(4) for l in range(w + 1, 4)]
    r = [0.0] * 4
    for step in range(201):
        loss = sum(-logsig(r[w] - r[l]) for w, l in pairs) / len(pairs)
        if step == 0:
            loss0 = loss
        if step == 200:
            break
        g = [0.0] * 4
        for w, l in pairs:
            q = sig(-(r[w] - r[l])) / len(pairs)
            g[w] -= q
            g[l] += q
        r = [r[i] - 1.0 * g[i] for i in range(4)]
    return {"scores": [round(x, 3) for x in r], "loss0": round(loss0, 4), "loss200": round(loss, 4), "p_a_over_d": round(sig(r[0] - r[3]), 4)}


def main():
    P = pair()
    res = {"sumlog_chosen": round(P["sumlog_c"], 3), "sumlog_rejected": round(P["sumlog_r"], 3), "tokens": [len(CH), len(RJ)], "methods": {}}
    for m in METHODS:
        o, t = P["first"][m], P["train"][m][400]
        res["methods"][m] = {"loss0": round(o["loss"], 4), "push_chosen0": round(o["gc"], 4), "push_rejected0": round(o["gr"], 4),
                             "logp_chosen400": round(t["Sc"], 2), "logp_rejected400": round(t["Sr"], 2), "margin400": round(t["margin"], 3)}
    res["bt_fit"] = bt_fit()
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    json.dump(res, open(os.path.join(HERE, "out", "pair_toy.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
