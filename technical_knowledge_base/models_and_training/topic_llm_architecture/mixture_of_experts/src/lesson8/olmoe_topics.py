"""olmoe_topics.py (CPU): do OLMoE's experts follow the token or the topic? Reads olmoe_route.npz (olmoe_route.py).
For each layer, each token's first-choice expert (the one the router scores highest). Over all pairs of tokens in different articles,
the share of pairs that get the same first-choice expert, for four kinds of pair:
  same token, same topic;  same token, different topic;  different token, same topic;  different token, different topic (the control:
  what two unrelated tokens share by chance, given how unevenly the experts are used).
Pairs are counted from group sizes (no pair is listed), so every pair of the ~10^10 counts once; a token type with many uses counts
more (pair-weighted). A second, token-balanced version averages each token type's own rate (types seen at least 5 times in at least
2 topics), so " the" does not dominate; within a topic it counts only pairs from different articles. -> out/olmoe_topics.json"""
import json, os
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); BIG = os.path.expanduser("~/kb_data/llm_architecture/l8")


def pair_counts(keys, e, E):
    """For a grouping given by integer keys (n,), return (pairs sharing the key, pairs sharing the key and the expert), self-pairs excluded,
    ordered pairs."""
    _, inv = np.unique(keys, return_inverse=True)
    n_g = np.bincount(inv); ge = np.bincount(inv * E + e, minlength=len(n_g) * E)
    return float((n_g.astype(np.float64) ** 2).sum() - len(keys)), float((ge.astype(np.float64) ** 2).sum() - len(keys))


def kinds(ids, doc, topic, e, E):
    V = int(ids.max()) + 1; D = int(doc.max()) + 1
    k = {"all": np.zeros_like(ids), "t": ids, "a": topic, "ta": ids * 4 + topic, "d": doc, "td": ids.astype(np.int64) * D + doc}
    P = {n: pair_counts(v, e, E) for n, v in k.items()}
    def sub(*terms):  # signed combination of (pairs, agree)
        return [sum(s * P[n][j] for s, n in terms) for j in (0, 1)]
    out = {"same token, same topic": sub((1, "ta"), (-1, "td")),               # same type and topic, other article
           "same token, different topic": sub((1, "t"), (-1, "ta")),
           "different token, same topic": sub((1, "a"), (-1, "d"), (-1, "ta"), (1, "td")),
           "different token, different topic": sub((1, "all"), (-1, "a"), (-1, "t"), (1, "ta"))}
    return {n: dict(pairs=p, rate=round(a / p, 4)) for n, (p, a) in out.items()}


def balanced(ids, doc, topic, e, E, min_n=5):
    """Average over token types seen >= min_n times in >= 2 topics: the type's rate of same first-choice expert across topics, and within a
    topic but in another article (pairs inside one article are left out, as in kinds())."""
    order = np.argsort(ids, kind="stable"); ids_s, top_s, e_s, d_s = ids[order], topic[order], e[order], doc[order]
    cuts = np.flatnonzero(np.diff(ids_s)) + 1; across, within = [], []
    for a, b in zip(np.r_[0, cuts], np.r_[cuts, len(ids_s)]):
        if b - a < min_n: continue
        t, x, d = top_s[a:b], e_s[a:b], d_s[a:b]
        if len(np.unique(t)) < 2: continue
        n = b - a
        def pc(keys):  # (pairs sharing the key, of which same expert), ordered, self-pairs excluded
            _, inv = np.unique(keys, return_inverse=True); ng = np.bincount(inv); ge = np.bincount(inv * E + x, minlength=len(ng) * E)
            return float((ng.astype(np.float64) ** 2).sum() - n), float((ge.astype(np.float64) ** 2).sum() - n)
        pa, sa = pc(np.zeros(n, dtype=np.int64)); pt, st = pc(t); pd, sd = pc(d)
        if pa - pt > 0: across.append((sa - st) / (pa - pt))
        if pt - pd > 0: within.append((st - sd) / (pt - pd))
    return dict(types=len(across), across_topics=round(float(np.mean(across)), 4), within_topic=round(float(np.mean(within)), 4), within_types=len(within))


def biggest_topic_expert(topic, top_l, pure=0.75):
    """Among experts that take `pure` or more of their first choices from one topic, the one with the most first choices: its share of all
    first choices, its topic's share of them, and how often it is the first choice and one of the chosen 8 for tokens of that topic and of
    the other topics (the chosen 8 are what the model runs)."""
    e = top_l[:, 0].astype(np.int64); best = None
    for j in np.unique(e):
        m = e == j; t = np.bincount(topic[m], minlength=4); k = int(t.argmax())
        if t[k] / m.sum() >= pure and (best is None or m.sum() > best[1]): best = (int(j), int(m.sum()), k)
    if best is None: return None
    j, n, k = best; first = e == j; any8 = (top_l == j).any(1); sp = topic == k
    load = float((top_l == j).sum() / top_l.size)   # its load: share of all 8 choices
    return dict(expert=j, topic=k, share_all=round(n / len(e), 4), load=round(load, 4), topic_share=round(float(sp[first].mean()), 4),
                first_topic=round(float(first[sp].mean()), 4), first_other=round(float(first[~sp].mean()), 4),
                top8_topic=round(float(any8[sp].mean()), 4), top8_other=round(float(any8[~sp].mean()), 4))


def purity(ids, doc, topic, e, E, pt, rng, shuffles=5, pure=0.75, min_share=0.005, top8=None):
    """Experts as topic experts: for experts with at least min_share of the tokens, the share of an expert's tokens that come from its
    most common topic. Counts the experts at or above `pure`, the tokens they take, the purest expert, what its tokens alone would predict
    (each token occurrence counted by its type's own topic mix, pt), and the same counts with the articles' topics shuffled (the control:
    what grouping by article alone gives)."""
    def stats(t):
        c = np.zeros((E, 4)); np.add.at(c, (e, t), 1); n = c.sum(1); ok = n >= min_share * len(e)
        share = np.where(ok, c.max(1) / np.maximum(n, 1), 0); return c, n, ok, share
    c, n, ok, share = stats(topic); j = int(np.argmax(share)); k = int(c[j].argmax())
    ex = np.zeros((E, 4)); np.add.at(ex, e, pt[ids])
    sh = []
    for _ in range(shuffles):
        perm = rng.permutation(int(doc.max()) + 1)
        doc_topic = np.zeros(int(doc.max()) + 1, dtype=np.int64); doc_topic[doc] = topic; t2 = doc_topic[perm][doc]
        _, _, ok2, share2 = stats(t2); sh.append((int((share2 >= pure).sum()), float(share2.max())))
    vals, cnts = np.unique(ids[e == j], return_counts=True); o = np.argsort(-cnts)[:6]
    return dict(experts=int(ok.sum()), pure=int((share >= pure).sum()), pure_tokens=round(float(n[share >= pure].sum() / len(e)), 4),
                top=dict(expert=j, topic=k, tokens=int(n[j]), share=round(float(share[j]), 4), token_only=round(float(ex[j, k] / n[j]), 4),
                         top8_topic=round(float((top8 == j).any(1)[topic == k].mean()), 4), top8_other=round(float((top8 == j).any(1)[topic != k].mean()), 4),
                         of_topic=round(float(c[j, k] / (topic == k).sum()), 4), common=[[int(vals[i]), int(cnts[i])] for i in o]),
                shuffled_pure=round(float(np.mean([a for a, _ in sh])), 2), shuffled_max=round(float(np.max([b for _, b in sh])), 4))


z = np.load(os.path.join(BIG, "olmoe_route.npz")); ids, doc, topic, top = z["ids"].astype(np.int64), z["doc"], z["topic"].astype(np.int64), z["top"]
E = 64; L = top.shape[1]
res = dict(tokens=int(len(ids)), articles=int(doc.max() + 1), types=int(len(np.unique(ids))), layers=[],
           topic_tokens=[int((topic == k).sum()) for k in range(4)])
ct = np.zeros((int(ids.max()) + 1, 4)); np.add.at(ct, (ids, topic), 1); pt = ct / np.maximum(ct.sum(1, keepdims=True), 1)
rng = np.random.default_rng(0)
for l in range(L):
    e = top[:, l, 0].astype(np.int64)
    load = np.bincount(e, minlength=E) / len(e)
    res["layers"].append(dict(layer=l + 1, pairs=kinds(ids, doc, topic, e, E), balanced=balanced(ids, doc, topic, e, E),
                              busiest_share=round(float(load.max()), 4), busiest_expert=int(load.argmax()), busiest_load8=round(float((np.bincount(top[:, l, :].astype(np.int64).ravel(), minlength=E) / top[:, l, :].size).max()), 4), chance=round(float((load ** 2).sum()), 4),
                              purity=purity(ids, doc, topic, e, E, pt, rng, top8=top[:, l, :].astype(np.int64)), biggest=biggest_topic_expert(topic, top[:, l, :].astype(np.int64))))
    p = res["layers"][-1]["pairs"]; print(l + 1, {k: v["rate"] for k, v in p.items()}, res["layers"][-1]["balanced"], res["layers"][-1]["purity"])
json.dump(res, open(os.path.join(H, "out/olmoe_topics.json"), "w"), indent=1)
