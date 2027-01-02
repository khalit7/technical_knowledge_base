"""example.py: the lesson's worked instances, from the saved readings (CPU, seconds).

1. The example person, chosen by a fixed rule before looking at lens readings: the first two-hop person on rung 1,000 (by
   id) whose town's first token belongs to no other town and no country, and whom all three seeds answer wrong (their
   country is not first among the 8 countries at the output). For that person, every seed, every reading, both lenses
   (the tuned lens when its translators exist): the top 3 tokens and their probabilities at the last token of the
   two-hop question, the rank of the town's and the country's first token, and at the one-hop town prompt the same.
2. One KL worked by hand: TinyStories validation context 0, the position given below, seed 0, reading 3 (the stream after
   block 3): the five most likely tokens of the output and of the reading, and the full KL.
Writes src/l4/out/example.json.
"""
import os, json, numpy as np, torch
from collections import Counter
from lens_lib import *
torch.set_num_threads(1)
cnt = Counter(TOWN_T.tolist()); cs = set(COUNTRY_T.tolist())
R0 = load_reads(0, 7539)
E = [np.load(os.path.join(L4, f"eval_logit_s{s}_7539.npz")) for s in range(3)]
pick = None
for i in range(600, 1200):
    tt = TOWN_T[R0["town"][i]]
    if R0["two_hop"][i] and R0["rung"][i] == 1000 and cnt[tt] == 1 and tt not in cs and all(E[s]["crank"][i, 6] != 1 for s in range(3)):
        pick = i; break
pid = int(R0["person"][pick]); P = FACTS["people"][pid]
out = dict(person=P, row_q=pick, row_town=pick - 600, town_tok=TOK.id_to_token(int(TOWN_T[R0["town"][pick]])).replace("Ġ", " "),
           country_tok=TOK.id_to_token(int(COUNTRY_T[R0["country"][pick]])).replace("Ġ", " "), seeds={})
def tk(t): return TOK.id_to_token(int(t)).replace("Ġ", " ")
with torch.no_grad():
    for s in range(3):
        R = load_reads(s, 7539); H = Head(s, 7539); lenses = {"logit": None}
        tp = os.path.join(L4, f"tuned_s{s}_7539.pt")
        if os.path.exists(tp):
            T = Tuned(); T.load_state_dict(torch.load(tp, map_location="cpu")["state"]); lenses["tuned"] = T
        so = {}
        for ln, T in lenses.items():
            for nm, row in (("q", pick), ("town", pick - 600)):
                rr = []
                for b in range(7):
                    h = torch.as_tensor(R["world"][row, b]).float()
                    lg = H(T(h, b) if T is not None else h); p = lg.softmax(-1); top = p.topk(3)
                    rk = lambda t: int((lg > lg[int(t)]).sum()) + 1
                    cl = lg[torch.as_tensor(COUNTRY_T)]
                    rr.append(dict(top=[[tk(t), round(float(v), 4)] for v, t in zip(top.values, top.indices)],
                                   rank_town=rk(TOWN_T[R["town"][row]]), rank_country=rk(COUNTRY_T[R["country"][row]]),
                                   p_town=round(float(p[int(TOWN_T[R["town"][row]])]), 4), p_country=round(float(p[int(COUNTRY_T[R["country"][row]])]), 4),
                                   country_pick=COUNTRIES[int(cl.argmax())], country_rank8=int((cl > cl[int(R["country"][row])]).sum()) + 1))
                so[f"{ln}_{nm}"] = rr
        out["seeds"][str(s)] = so
    # 2. one KL by hand: seed 0, TinyStories context 0, reading 3
    items = [i for i in torch.load(os.path.join(IT, "magpie", "evalset.pt")) if i["kind"] == "tinystories"]
    ids = items[0]["ids"]; H = Head(0, 7539); R = R0
    # the position: among positions 20 to 120 of context 0 whose output gives its top token at least 0.3, the one whose
    # KL at reading 3 is closest to the mean KL at reading 3 over all TinyStories positions (out/eval_logit_s0_7539.json)
    mean3 = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "eval_logit_s0_7539.json")))["ts"]["kl"][3]
    cand = []
    for q in range(20, 121):
        a_ = H(torch.as_tensor(R["ts"][0, q, 6]).float()).log_softmax(-1); b_ = H(torch.as_tensor(R["ts"][0, q, 3]).float()).log_softmax(-1)
        if a_.exp().max() >= 0.3: cand.append((abs(float((a_.exp() * (a_ - b_)).sum()) - mean3), q))
    pos = min(cand)[1]
    lf = H(torch.as_tensor(R["ts"][0, pos, 6]).float()); lb = H(torch.as_tensor(R["ts"][0, pos, 3]).float())
    lpf, lpb = lf.log_softmax(-1), lb.log_softmax(-1); pf = lpf.exp(); pb = lpb.exp()
    terms = pf * (lpf - lpb)
    topf = pf.topk(5).indices
    out["kl_example"] = dict(context=TOK.decode(ids[max(0, pos - 14):pos + 1]), next_token=tk(ids[pos + 1]), pos=pos, reading=3,
                             rows=[dict(tok=tk(t), p_final=round(float(pf[t]), 4), q_b=round(float(pb[t]), 4), term=round(float(terms[t]), 4)) for t in topf],
                             top_reading=[[tk(t), round(float(pb[t]), 4)] for t in pb.topk(5).indices],
                             kl=round(float(terms.sum()), 4), kl_top5=round(float(terms[topf].sum()), 4))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "example.json"), "w"), indent=1)
print(P["name"], P["town"], P["country"], out["town_tok"], out["country_tok"])
for s in range(3):
    print("seed", s, [(r["top"][0][0], r["rank_town"], r["rank_country"]) for r in out["seeds"][str(s)]["logit_q"]], out["seeds"][str(s)]["logit_q"][6]["country_pick"])
print(json.dumps(out["kl_example"], indent=0))
