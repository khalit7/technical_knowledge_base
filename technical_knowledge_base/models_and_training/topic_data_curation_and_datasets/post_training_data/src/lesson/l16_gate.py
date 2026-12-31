"""Self-Instruct's ROUGE-L gate, run on a real human-written instruction set (Dolly 15k) and on lesson 16's toy rows.

The gate (Self-Instruct, arXiv 2212.10560v2, section 2.2): a new instruction joins the pool only if its ROUGE-L with
every instruction already in the pool is below 0.7. ROUGE-L F = 2 LCS / (len a + len b) on rouge_score's tokens
(lower case, runs of [a-z0-9]); LCS is the longest common subsequence of words.
Part 1, the printed code: gate() below, run as written on Dolly's first 2,000 instructions in file order.
Part 2, the whole set: every pair that can reach 0.7 is found with a token-overlap bound (LCS <= shared words) and
scored exactly; the file-order replay then gives the same verdicts as gate() would (checked on part 1's 2,000).
Part 2b, the released code: Self-Instruct's bootstrap_instructions.py (line 200) and Alpaca's generate_instruction.py
(line 196, commit 761dc5bf) reject when rouge_score's F-score is > 0.7, computed in floats as 2PR/(P+R) with
P = LCS/len(pool instruction), R = LCS/len(candidate); a pair at exactly 0.7 can come out 0.7000000000000001.
Part 3: the near-duplicate rows of lesson 16's neardup30 arm against the rows they repeat, and random distinct pairs.
Dolly: databricks/databricks-dolly-15k @ bdd27f4d, databricks-dolly-15k.jsonl (sha256 2df90833...). CC-BY-SA-3.0.
Output: lesson/out/l16_gate.json.  usage: l16_gate.py  (nice -n 15, one core)
"""
import json, os, re, random, hashlib
from collections import Counter
import numpy as np

L16 = os.path.expanduser(os.environ.get("L16", "~/kb_data/data/l16")); HERE = os.path.dirname(os.path.abspath(__file__))
TOK = re.compile(r"[a-z0-9]+")


# ---------------------------------------------------------------- printed on the page (section 3)
def words(s):
    return re.findall(r"[a-z0-9]+", s.lower())


def lcs(a, b):                  # longest common subsequence of two word lists
    prev = [0] * (len(b) + 1)
    for x in a:
        cur = [0]
        for j, y in enumerate(b):
            cur.append(prev[j] + 1 if x == y else max(prev[j + 1], cur[j]))
        prev = cur
    return prev[-1]


def rouge_l(a, b):
    return 2 * lcs(a, b) / (len(a) + len(b)) if a and b else 0.0


def gate(candidates, pool, threshold=0.7):
    kept, rejected = [], []
    for c in candidates:
        w = words(c)
        best = max((rouge_l(w, p) for p in pool), default=0.0)
        if best < threshold:
            pool.append(w); kept.append(c)
        else:
            rejected.append((c, round(best, 2)))
    return kept, rejected
# ----------------------------------------------------------------


def pairs_over(T, lo=0.7):
    """All pairs (i, j, F) with ROUGE-L F >= lo, exactly: sparse word-overlap bound, then LCS on survivors."""
    from scipy import sparse
    vocab, rows, cols = {}, [], []
    for i, t in enumerate(T):
        seen = Counter()
        for w in t:
            seen[w] += 1; rows.append(i); cols.append(vocab.setdefault((w, seen[w]), len(vocab)))
    X = sparse.csr_matrix((np.ones(len(rows), np.float32), (rows, cols)), shape=(len(T), len(vocab))); XT = X.T.tocsr()
    lens = np.array([len(t) for t in T], np.float32); out = []
    for s in range(0, len(T), 1000):
        O = (X[s:s + 1000] @ XT).toarray()
        for r in range(O.shape[0]):
            i = s + r; bound = 2 * O[r] / (lens[i] + lens + 1e-9)
            for j in np.nonzero(bound >= lo - 1e-9)[0]:
                if j > i:
                    f = rouge_l(T[i], T[j])
                    if f >= lo - 1e-9: out.append((i, int(j), f))
    return out


def replay(pairs, n, threshold=0.7, strict=False):
    """File-order gate from the pair list: row j is rejected if an earlier kept row scores >= threshold (> if strict)."""
    earlier = {}
    for i, j, f in pairs:
        if (f > threshold + 1e-9) if strict else (f >= threshold - 1e-9): earlier.setdefault(j, []).append(i)
    kept = np.ones(n, bool)
    for j in range(n):
        if any(kept[i] for i in earlier.get(j, [])): kept[j] = False
    return kept


def f_rouge_score(L, n_pool, n_cand):
    """rouge_score's float F (scoring.fmeasure): precision L/len(prediction = pool), recall L/len(target = candidate)."""
    p, r = L / n_pool, L / n_cand
    return 2 * p * r / (p + r) if p + r > 0 else 0.0


def match(c, cands, kept):
    """The instruction admitted before c (file order) that c scored highest against: for the page's figure."""
    w, ks, before = words(c), set(kept), []
    for x in cands:
        if x == c: break
        if x in ks: before.append(x)
    return max(before, key=lambda p: rouge_l(w, words(p))) if before else ""


def main():
    path = os.path.join(L16, "dl", "dolly", "databricks-dolly-15k.jsonl")
    assert hashlib.sha256(open(path, "rb").read()).hexdigest().startswith("2df9083338b4abd6")
    rows = [json.loads(x) for x in open(path)]; instr = [r["instruction"] for r in rows]; T = [words(x) for x in instr]
    # part 1: the printed gate, as written, on the first 2,000
    k1, rej1 = gate(instr[:2000], [])
    # part 2: the whole set
    P = pairs_over(T); best = np.zeros(len(T))
    for i, j, f in P: best[i] = max(best[i], f); best[j] = max(best[j], f)
    kept = replay(P, len(T)); kept_strict = replay(P, len(T), strict=True)
    assert int((~kept[:2000]).sum()) == len(rej1), (int((~kept[:2000]).sum()), len(rej1))
    PL = [(i, j, lcs(T[i], T[j])) for i, j, f in P]
    exact07 = sum(1 for i, j, L in PL if 20 * L == 7 * (len(T[i]) + len(T[j])))
    float_over = [(i, j, f_rouge_score(L, len(T[i]), len(T[j]))) for i, j, L in PL]
    exact07_float_over = sum(1 for (i, j, L), (_, _, g) in zip(PL, float_over) if 20 * L == 7 * (len(T[i]) + len(T[j])) and g > 0.7)
    kept_code = replay([(i, j, 1.0 if g > 0.7 else 0.0) for i, j, g in float_over], len(T), threshold=0.7, strict=True)
    gt = [(i, j) for i, j, L in PL if 20 * L > 7 * (len(T[i]) + len(T[j]))]; above = set(x for p_ in gt for x in p_)
    ex = sorted([p for p in P if p[2] < 1], key=lambda p: -p[2])
    pick = lambda lo, hi: [dict(a=instr[i], b=instr[j], f=round(f, 2)) for i, j, f in ex if lo <= f < hi][:6]
    exact_rep = sum(1 for i, j, f in P if f >= 1 - 1e-9)
    # part 3: the toy arm's near duplicates
    nd = [json.loads(x) for x in open(os.path.join(L16, "sft", "neardup30.jsonl"))]
    q = lambda r: words(r["prompt"].split("User: ")[1].split("\nAssistant")[0])
    dup = [rouge_l(q(nd[r["of"]]), q(r)) for r in nd if r["kind"] == "near duplicate"]
    rng = random.Random(0); base = [r for r in nd if r["kind"] == "right"]
    rnd = [rouge_l(q(a), q(b)) for a, b in (rng.sample(base, 2) for _ in range(6000))]
    out = dict(dolly=dict(n=len(T), pairs_ge_07=len(P), rows_with_neighbour_ge_07=int((best >= 0.7 - 1e-9).sum()),
                          rejected_file_order=int((~kept).sum()), rejected_file_order_strict=int((~kept_strict).sum()),
                          rejected_file_order_released_code=int((~kept_code).sum()), pairs_exactly_07=exact07,
                          pairs_exactly_07_float_over=exact07_float_over, rows_with_neighbour_over_07=len(above),
                          pairs_exact_same_words=exact_rep, printed_gate_first2000_rejected=len(rej1),
                          examples_high=pick(0.9, 1.0), examples_mid=pick(0.7, 0.8),
                          rejected_first2000=[dict(c=c, best=b, match=match(c, instr[:2000], k1)) for c, b in rej1[:12]]),
               toy=dict(neardup_pairs=len(dup), neardup_min=min(dup), neardup_mean=float(np.mean(dup)),
                        neardup_share_ge_07=float(np.mean(np.array(dup) >= 0.7 - 1e-9)),
                        random_pairs=len(rnd), random_max=max(rnd), random_mean=float(np.mean(rnd)),
                        random_share_ge_07=float(np.mean(np.array(rnd) >= 0.7 - 1e-9))))
    json.dump(out, open(os.path.join(HERE, "out", "l16_gate.json"), "w"), indent=1)
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if not kk.startswith(("examples", "rejected_first"))} for k, v in out.items()}, indent=1))


if __name__ == "__main__":
    main()
