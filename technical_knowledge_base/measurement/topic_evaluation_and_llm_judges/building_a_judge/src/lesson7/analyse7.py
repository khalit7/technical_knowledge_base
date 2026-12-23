"""analyse7.py: every number of lesson 7's robin sections, from the verdicts (claude_cache.jsonl, out/qwen_7b.json,
out/qwen_1.5b.json) and the items ($EVAL_L7/items.json). Writes out/lesson7.json; prints a summary.

  python3 analyse7.py [test|dev]     (default test: the gold slice; dev only checks the prompts)

Verdicts per pair: 'x' robin-dpo's story better, 'y' robin-grpo's, 't' tie. A judge's verdict on a pair is its
both-orders verdict (jobs7.both): a story wins only if both orders pick it. The binary question for sensitivity,
specificity and the correction: "is robin-grpo's story the better one?" (y against x or t).
"""
import collections, json, math, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import jobs7 as J  # noqa: E402

OPUS, SONNET = "claude-opus-5-5", "claude-sonnet-5-6"
Z = 1.96


def load_claude():
    C = collections.defaultdict(dict)
    T = {}
    for line in open(os.path.join(HERE, "claude_cache.jsonl")):
        r = json.loads(line)
        who = "opus" if r["model"] == OPUS else "sonnet"
        C[(who, r["kind"])][(r["p"], r["i"], r["order"])] = J.xy(r["verdict"], r["order"])
        T[(who, r["kind"], r["p"], r["i"], r["order"])] = r["text"]
    return C, T


def load_qwen(size):
    f = os.path.join(HERE, f"out/qwen_{size}.json")
    Q = collections.defaultdict(lambda: collections.defaultdict(list))
    if not os.path.exists(f):
        return Q
    for kind, p, i, o, s, v in json.load(open(f))["verdicts"]:
        Q[kind][(p, i, o)].append(J.xy(v, o))
    return Q


def maj(vs):
    """Majority of several verdicts ('x', 'y', 't'); no majority is a tie."""
    c = collections.Counter(vs).most_common()
    if not c:
        return "n"
    if len(c) > 1 and c[0][1] == c[1][1]:
        return "t"
    return c[0][0] if c[0][1] * 2 > len(vs) else "t"


def gold_of(R, keys, C):
    G, how = {}, {}
    for p, i in keys:
        g = J.gold_rule(R[p], R[p]["pairs"][i])
        if g is not None:
            G[(p, i)], how[(p, i)] = g, "rule"
        else:
            d = C[("opus", "gold")]
            if (p, i, 0) in d and (p, i, 1) in d:
                G[(p, i)], how[(p, i)] = J.both(d[(p, i, 0)], d[(p, i, 1)]), "rubric"
    return G, how


def judge_both(d, keys, order=None):
    """{key: verdict} from {(p, i, order): verdict}; order=None is both orders, 0 or 1 a single order."""
    out = {}
    for p, i in keys:
        if order is None:
            if (p, i, 0) in d and (p, i, 1) in d:
                out[(p, i)] = J.both(d[(p, i, 0)], d[(p, i, 1)])
        elif (p, i, order) in d:
            out[(p, i)] = d[(p, i, order)]
    return out


def conf(G, V, keys):
    tp = fn = fp = tn = 0
    for k in keys:
        z, zh = G[k] == "y", V[k] == "y"
        tp += z and zh; fn += z and not zh; fp += (not z) and zh; tn += (not z) and not zh
    m1, m0 = tp + fn, fp + tn
    return {"tp": tp, "fn": fn, "fp": fp, "tn": tn, "m1": m1, "m0": m0, "sens": tp / m1 if m1 else None,
            "spec": tn / m0 if m0 else None, "acc": (tp + tn) / len(keys), "judge_rate": (tp + fp) / len(keys),
            "gold_rate": m1 / len(keys), "J": (tp / m1 + tn / m0 - 1) if m1 and m0 else None}


def kappa3(G, V, keys):
    labs = "xty"
    cm = [[0] * 3 for _ in range(3)]
    for k in keys:
        cm[labs.index(G[k])][labs.index(V[k] if V[k] != "n" else "t")] += 1   # an unreadable verdict counts as a tie
    n = len(keys)
    po = sum(cm[a][a] for a in range(3)) / n
    pe = sum(sum(cm[a]) * sum(cm[b][a] for b in range(3)) for a in range(3)) / n / n
    return {"cm": cm, "po": po, "pe": pe, "kappa": (po - pe) / (1 - pe) if pe < 1 else None}


def paired(G, Va, Vb, keys, binary=True):
    """Lever b minus judge a: difference in the share of pairs judged right (binary question, or the three-way verdict),
    lesson 1's paired standard error and 95% interval."""
    if binary:
        ra = [(G[k] == "y") == (Va[k] == "y") for k in keys]
        rb = [(G[k] == "y") == (Vb[k] == "y") for k in keys]
    else:
        ra = [G[k] == (Va[k] if Va[k] != "n" else "t") for k in keys]
        rb = [G[k] == (Vb[k] if Vb[k] != "n" else "t") for k in keys]
    d = [int(b) - int(a) for a, b in zip(ra, rb)]
    n = len(d)
    m = sum(d) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in d) / (n - 1)) if n > 1 else 0
    se = sd / math.sqrt(n)
    return {"a": sum(ra) / n, "b": sum(rb) / n, "diff": m, "se": se, "lo": m - Z * se, "hi": m + Z * se,
            "better": sum(1 for x in d if x > 0), "worse": sum(1 for x in d if x < 0), "n": n}


def boot_J(G, Va, Vb, keys, B=2000, seed=7):
    """Paired bootstrap of J(b) - J(a): resample the pairs with replacement (lesson 1), the same draw for both judges."""
    rnd = random.Random(seed)
    n = len(keys)
    diffs = []
    for _ in range(B):
        ks = [keys[rnd.randrange(n)] for _ in range(n)]
        ca, cb = conf(G, Va, ks), conf(G, Vb, ks)
        if ca["J"] is None or cb["J"] is None:
            continue
        diffs.append(cb["J"] - ca["J"])
    diffs.sort()
    a, b = conf(G, Va, keys)["J"], conf(G, Vb, keys)["J"]
    return {"a": a, "b": b, "diff": b - a, "lo": diffs[int(0.025 * len(diffs))], "hi": diffs[int(0.975 * len(diffs)) - 1],
            "B": len(diffs)}


def rogan_gladen(p, n, m0, m1, q0, q1):
    """Rogan-Gladen estimate and the adjusted interval of Lee et al. (arXiv 2511.21140, eqs. 7 to 12), as the old
    page's LJ.correct: add z^2/2 successes to p's count, one success and one failure to each calibration rate."""
    z2 = Z * Z
    est = (p + q0 - 1) / (q0 + q1 - 1)
    nt, m0t, m1t = n + z2, m0 + 2, m1 + 2
    pt = (n * p + z2 / 2) / (n + z2)
    q0t, q1t = (m0 * q0 + 1) / (m0 + 2), (m1 * q1 + 1) / (m1 + 2)
    den = q0t + q1t - 1
    tt = (pt + q0t - 1) / den
    dt = 2 * z2 * (-(1 - tt) * q0t * (1 - q0t) / m0t + tt * q1t * (1 - q1t) / m1t)
    se = math.sqrt(pt * (1 - pt) / nt + (1 - tt) ** 2 * q0t * (1 - q0t) / m0t + tt * tt * q1t * (1 - q1t) / m1t) / den
    c = tt + dt
    return {"est": est, "lo": max(0.0, c - Z * se), "hi": min(1.0, c + Z * se), "centre": c, "se": se, "den": den,
            "youden": q0 + q1 - 1}


def wilson(k, n):
    ph = k / n
    dn = 1 + Z * Z / n
    ce = (ph + Z * Z / (2 * n)) / dn
    hw = Z * math.sqrt(ph * (1 - ph) / n + Z * Z / (4 * n * n)) / dn
    return {"est": ph, "lo": max(0.0, ce - hw), "hi": min(1.0, ce + hw)}


def main():
    sl = sys.argv[1] if len(sys.argv) > 1 else "test"
    R = J.load()
    C, T = load_claude()
    Q7, Q15 = load_qwen("7b"), load_qwen("1.5b")
    keys = J.slice_keys(sl)
    G, how = gold_of(R, keys, C)
    keys = [k for k in keys if k in G]
    out = {"slice": sl, "n": len(keys), "gold": collections.Counter(G[k] for k in keys),
           "gold_by_how": {h: collections.Counter(G[k] for k in keys if how[k] == h) for h in ("rule", "rubric")}}
    # Opus's two orders on the rubric pairs: how often they agree
    d = C[("opus", "gold")]
    rk = [k for k in keys if how[k] == "rubric"]
    out["gold_orders"] = {"pairs": len(rk), "same": sum(d[(p, i, 0)] == d[(p, i, 1)] for p, i in rk),
                          "pick_pick_disagree": sum(d[(p, i, 0)] in "xy" and d[(p, i, 1)] in "xy" and d[(p, i, 0)] != d[(p, i, 1)] for p, i in rk)}
    J7 = {}
    for kind in ("base", "ref", "rubric", "check", "noreason", "built"):
        if Q7[kind]:
            J7["qwen7b_" + kind] = judge_both({k: v[0] for k, v in Q7[kind].items()}, keys)
    if Q7["sample"]:
        J7["qwen7b_sample3"] = judge_both({k: maj(v) for k, v in Q7["sample"].items()}, keys)
        J7["qwen7b_sample1"] = judge_both({k: v[0] for k, v in Q7["sample"].items()}, keys)
    if Q7["base"]:
        J7["qwen7b_base_order0"] = judge_both({k: v[0] for k, v in Q7["base"].items()}, keys, 0)
        J7["qwen7b_base_order1"] = judge_both({k: v[0] for k, v in Q7["base"].items()}, keys, 1)
    for kind in ("base", "built"):
        if Q15[kind]:
            J7["qwen1.5b_" + kind] = judge_both({k: v[0] for k, v in Q15[kind].items()}, keys)
    for kind in ("base", "ref", "built"):
        if C[("sonnet", kind)]:
            J7["sonnet_" + kind] = judge_both(C[("sonnet", kind)], keys)
    if C[("sonnet", "base")]:
        J7["sonnet_base_order0"] = judge_both(C[("sonnet", "base")], keys, 0)
        J7["sonnet_base_order1"] = judge_both(C[("sonnet", "base")], keys, 1)  # round 4: the other single order
    if all(x in J7 for x in ("sonnet_base", "qwen7b_base", "qwen1.5b_base")):
        J7["jury"] = {k: maj([t if t != "n" else "t" for t in (J7["sonnet_base"][k], J7["qwen7b_base"][k], J7["qwen1.5b_base"][k])]) for k in keys
                      if all(k in J7[j] for j in ("sonnet_base", "qwen7b_base", "qwen1.5b_base"))}
    out["judges"] = {}
    for name, V in J7.items():
        ks = [k for k in keys if k in V]
        if len(ks) < len(keys):
            out["judges"][name] = {"missing": len(keys) - len(ks)}
            continue
        r = conf(G, V, ks)
        r.update({"dist": collections.Counter(V[k] for k in ks), "three_way": kappa3(G, V, ks),
                  "unreadable": sum(V[k] == "n" for k in ks)})
        out["judges"][name] = r
    base = {"qwen7b": J7.get("qwen7b_base"), "sonnet": J7.get("sonnet_base")}
    out["levers"] = {}
    for name, V in J7.items():
        b = base["sonnet"] if name.startswith("sonnet") else base["qwen7b"]
        if b is None or name in ("qwen7b_base", "sonnet_base") or "missing" in out["judges"].get(name, {}):
            continue
        if name.startswith("qwen1.5b") or name == "jury":
            b = base["qwen7b"]
        out["levers"][name] = {"binary": paired(G, b, V, keys), "three_way": paired(G, b, V, keys, binary=False),
                               "J": boot_J(G, b, V, keys)}
    if "jury" in J7 and base["sonnet"] is not None:
        out["levers"]["jury_vs_sonnet"] = {"binary": paired(G, base["sonnet"], J7["jury"], keys),
                                           "three_way": paired(G, base["sonnet"], J7["jury"], keys, binary=False),
                                           "J": boot_J(G, base["sonnet"], J7["jury"], keys)}
    if base["sonnet"] is not None and base["qwen7b"] is not None:
        out["levers"]["sonnet_vs_qwen"] = {"binary": paired(G, base["qwen7b"], base["sonnet"], keys),
                                           "three_way": paired(G, base["qwen7b"], base["sonnet"], keys, binary=False),
                                           "J": boot_J(G, base["qwen7b"], base["sonnet"], keys)}
    # the gold slice's own win rate for robin-grpo with a tie as half a win (lesson 6's measure), and its standard error
    sc = [{"y": 1.0, "t": 0.5, "x": 0.0}[G[k]] for k in keys]
    mu = sum(sc) / len(sc)
    out["gold_half"] = {"rate": mu, "se": math.sqrt(sum((v - mu) ** 2 for v in sc) / (len(sc) - 1) / len(sc))}
    json.dump(out, open(os.path.join(HERE, f"out/lesson7_{sl}.json"), "w"), indent=1, default=float)
    print(sl, "pairs", len(keys), "gold", dict(out["gold"]), "by how", {h: dict(c) for h, c in out["gold_by_how"].items()},
          "opus orders", out["gold_orders"])
    print(f"gold, tie as half: robin-grpo {out['gold_half']['rate']:.3f} (SE {out['gold_half']['se']:.3f})")
    for name, r in out["judges"].items():
        if "missing" in r:
            print(f"{name:20s} missing {r['missing']}")
            continue
        print(f"{name:20s} J {r['J']:.3f} unread {r['unreadable']} sens {r['tp']}/{r['m1']} spec {r['tn']}/{r['m0']} acc {r['acc']:.3f} 3way {r['three_way']['po']:.3f} "
              f"k {r['three_way']['kappa']:.2f} dist {dict(r['dist'])}")
    for name, r in out["levers"].items():
        b, t = r["binary"], r["three_way"]
        jj = r["J"]
        print(f"lever {name:20s} J {jj['a']:.3f}->{jj['b']:.3f} {jj['diff']:+.3f} ({jj['lo']:+.3f},{jj['hi']:+.3f})")
        print(f"      {name:20s} bin {b['a']:.3f}->{b['b']:.3f} {b['diff']:+.3f} ({b['lo']:+.3f},{b['hi']:+.3f})  "
              f"3way {t['a']:.3f}->{t['b']:.3f} {t['diff']:+.3f} ({t['lo']:+.3f},{t['hi']:+.3f})")


if __name__ == "__main__":
    main()
