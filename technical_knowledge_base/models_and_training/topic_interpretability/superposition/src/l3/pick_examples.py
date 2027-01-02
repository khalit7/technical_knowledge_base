"""pick_examples.py (lesson 3): the example neurons shown on the page, from seed 0's saved neuron values
(~/kb_data/interp/l3/magpie_s0_neurons.pt, written by magpie_neurons.py), classified with its rule.
Picks: (a) chosen by hand among seed 0's neurons that the count marks as two-concept (after reading the top tokens of
several): block 4, neuron 1030, a clear case of unrelated strong tokens; (b) by rule, the one-concept neuron with the
largest share of its top 50 in one concept, code tokens excluded (they are random tokens of every kind), ties broken by
the larger maximum. For each: its 10 strongest tokens with three tokens of context before.
Output out/examples.json (short, harmless excerpts of the invented world and children's stories)."""
import json, os, sys, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import magpie_neurons as MN                                   # noqa: E402
torch.set_num_threads(2)
D = torch.load(os.path.expanduser("~/kb_data/interp/l3/magpie_s0_neurons.pt"), weights_only=False)
C = MN.CONCEPTS; lab = D["lab"]; docs = D["docs"]
pos = [(d, j) for d, (_, ids, _) in enumerate(docs) for j in range(1, len(ids))]      # token index -> (doc, position)
RELATED = [{"person", "story name"}, {"town", "country"}, {"town", "language"}, {"country", "language"}]
def tokstr(i): return MN.T.id_to_token(i).replace("\u0120", " ").replace("\u010a", "\\n")
def card(b, u, K=10):
    A = D["acts"][b][:, u].float(); top = torch.topk(A, 50).indices
    cnt = {C[c]: int((lab[top] == c).sum()) for c in range(len(C))}
    rows = []
    for t in top[:K].tolist():
        d, j = pos[t]; ids = docs[d][1]
        ctx = "".join(tokstr(x) for x in ids[max(1, j - 3):j]); rows.append(dict(ctx=ctx, tok=tokstr(ids[j]), act=round(float(A[t]), 2),
                                                                                 concept=C[int(lab[t])] if lab[t] >= 0 else "none", kind=docs[d][0]))
    return dict(block=b, neuron=u, top50=cnt, max=round(float(A.max()), 2), rows=rows)
best2, best1 = None, None
for b in range(6):
    A_ = D["acts"][b].float(); base = torch.stack([(lab == c).float().mean() for c in range(len(C))])
    nc, tc, ts_, ok = MN.classify(A_, lab, base, MN.K_MAIN, MN.SHARE_MAIN, MN.LIFT_MAIN)
    for u in (nc == 2).nonzero().flatten().tolist():
        cs = ok[u].nonzero().flatten().tolist(); names = {C[c] for c in cs}
        if len(cs) != 2 or names in RELATED: continue
        A = D["acts"][b][:, u].float(); top = torch.topk(A, 50).indices
        share = sum(int((lab[top] == c).sum()) for c in cs) / 50
        if best2 is None or share > best2[0]: best2 = (share, b, u)
    for u in (nc == 1).nonzero().flatten().tolist():
        sh = float(ts_[u])
        if C[int(tc[u])] == "code": continue
        if best1 is None or sh > best1[0] or (sh == best1[0] and float(A_[:, u].max()) > best1[3]): best1 = (sh, b, u, float(A_[:, u].max()))
POLY = (4, 1030)
out = dict(poly=card(*POLY), poly_rule_best=list(best2), mono=card(best1[1], best1[2]), rule=__doc__.split("\n")[2:5])
json.dump(out, open(os.path.join(H, "out", "examples.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps(out, ensure_ascii=False)[:2000])
