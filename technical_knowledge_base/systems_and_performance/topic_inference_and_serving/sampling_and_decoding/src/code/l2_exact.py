"""l2_exact.py: exact counts over all 152,064 rows of the 7B's logits at chosen positions of the desk's polar-bear answer.

Reads the full logits that `l2_runs.py hf` kept outside the repo (~/kb_data/inference/l2/polar_logits.npy: transformers,
bf16 weights, logits in float32, one row per answer token) and the desk's answer (../runs/l2_desk.json). Writes
../out/l2_exact.json (committed): for each chosen position, the top tokens with their logits, the probabilities at
several temperatures, the tokens kept by top-k, top-p and min-p over all 152,064 rows, the mass beyond the top 20, the
penalised probabilities of a repeated token, and the 'rest' of the distribution as a 0.25-logit histogram for figures.

The sampler rules are vLLM 0.35.0's (v1/worker/gpu/sample/: temperature divides the logits; min-p drops tokens whose
probability is under min_p x the top token's; top-k keeps the k highest; top-p keeps the smallest set of the highest
whose probabilities reach p (vLLM's sort-based path keeps the token that crosses p); penalties: repetition divides a
positive logit and multiplies a negative one for every token in the prompt or the output so far, frequency subtracts
count x f, presence subtracts p for any token in the output so far).

  python3 l2_exact.py      (CPU, seconds; numpy)
"""
import json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
NPY = os.path.expanduser("~/kb_data/inference/l2/polar_logits.npy")
desk = json.load(open(os.path.join(HERE, "..", "runs", "l2_desk.json")))
pol = desk["polar"]
L = np.load(NPY).astype(np.float64)                     # [answer tokens, 152064]
V = L.shape[1]
REAL = 151665
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..", "src", "world")))
os.environ.setdefault("HF_HUB_OFFLINE", "1")
import serve_lib as S
tok = S.tokenizer(S.MODEL_7B)


def probs(z, T=1.0):
    y = z / T
    y = y - y.max()
    e = np.exp(y)
    return e / e.sum()


def keep_topk(p, k):
    return min(k, len(p))


def keep_topp(p, top_p):
    s = np.sort(p)[::-1]
    c = np.cumsum(s)
    return int(np.searchsorted(c, top_p) + 1)


def keep_minp(p, min_p):
    return int((p >= min_p * p.max()).sum())


def entropy(p):
    q = p[p > 0]
    return float(-(q * np.log(q)).sum())


def piece(i):
    return tok.decode([int(i)])


def describe(t, temps=(0.5, 0.7, 1.0, 1.5, 2.0)):
    z = L[t]
    order = np.argsort(-z)
    top = order[:20]
    d = {"t": t, "token_chosen": pol["ids"][t], "piece_chosen": piece(pol["ids"][t]),
         "context": tok.decode(pol["ids"][max(0, t - 12):t]),
         "top": [[int(i), piece(i), round(float(z[i]), 3)] for i in top],
         "logit_max": float(z.max()), "logit_min_real": float(z[:REAL].min()), "padded_max": float(z[REAL:].max()),
         "temps": {}}
    for T in temps:
        p = probs(z, T)
        d["temps"][str(T)] = {
            "top_probs": [round(float(p[i]), 6) for i in top],
            "beyond_top20": float(1 - p[top].sum()),
            "entropy": entropy(p), "effective": math.exp(entropy(p)),
            "kept": {"top_k_20": keep_topk(p, 20), "top_k_50": keep_topk(p, 50), "top_p_0.8": keep_topp(p, 0.8),
                     "top_p_0.9": keep_topp(p, 0.9), "top_p_0.95": keep_topp(p, 0.95), "min_p_0.05": keep_minp(p, 0.05),
                     "min_p_0.1": keep_minp(p, 0.1),
                     "qwen_topk20_then_topp0.8": keep_topp(np.sort(p)[::-1][:20] / np.sort(p)[::-1][:20].sum(), 0.8)},
            "padded_mass": float(p[REAL:].sum())}
    # the rest of the distribution (beyond the top 20) as a histogram of logits, for the figures
    rest = z[order[20:]]
    lo = math.floor(rest.min())
    b = np.floor((rest - lo) / 0.25).astype(int)
    cnt = np.bincount(b)
    d["rest_hist"] = [[round(lo + 0.25 * (k + 0.5), 3), int(c)] for k, c in enumerate(cnt.tolist()) if c]
    return d


def penalised(t, rep=1.0, freq=0.0, pres=0.0):
    z = L[t].copy()
    prompt = set(pol["prompt_ids"])
    out = pol["ids"][:t]
    cnt = {}
    for i in out:
        cnt[i] = cnt.get(i, 0) + 1
    seen = prompt | set(out)
    idx = np.array(sorted(seen))
    if rep != 1.0:
        zz = z[idx]
        z[idx] = np.where(zz > 0, zz / rep, zz * rep)
    for i, c in cnt.items():
        z[i] -= freq * c + pres
    return probs(z)


def find_positions():
    # every position's top-1 probability and entropy at T 1, to choose the lesson's examples
    rows = []
    for t in range(L.shape[0]):
        p = probs(L[t])
        rows.append((t, float(p.max()), entropy(p)))
    return rows


if __name__ == "__main__":
    rows = find_positions()
    if len(sys.argv) > 1 and sys.argv[1] == "scan":
        for t, p1, h in rows:
            print(t, repr(piece(pol["ids"][t])), round(p1, 4), round(h, 3), "|", tok.decode(pol["ids"][max(0, t - 8):t]).replace("\n", "\\n"))
        sys.exit(0)
    cfg = json.load(open(os.path.join(HERE, "l2_positions.json")))
    out = {"note": "written by src/code/l2_exact.py from the 7B's full logits (transformers, bf16) at the desk's polar-bear "
                   "answer; every count over all 152,064 rows", "rows": V, "real_rows": REAL,
           "answer_len": L.shape[0], "positions": {}}
    for name, t in cfg["positions"].items():
        out["positions"][name] = describe(t)
    # the repeated token: its probability under each penalty
    r = cfg["repeat"]
    t, target = r["t"], pol["ids"][r["t"]]
    pen = {}
    for label, kw in (("none", {}), ("rep_1.05", {"rep": 1.05}), ("rep_1.3", {"rep": 1.3}), ("freq_0.5", {"freq": 0.5}),
                      ("pres_0.5", {"pres": 0.5}), ("freq_1", {"freq": 1.0})):
        p = penalised(t, **kw)
        o = np.argsort(-p)[:5]
        pen[label] = {"target_p": float(p[target]), "top": [[piece(i), round(float(p[i]), 5)] for i in o]}
    prev = pol["ids"][:t]
    out["repeat"] = {"t": t, "piece": piece(target), "count_before_in_answer": prev.count(target),
                     "in_prompt": target in pol["prompt_ids"], "logit": float(L[t][target]),
                     "context": tok.decode(pol["ids"][max(0, t - 14):t]), "penalties": pen}
    # every position: top-1 probability (for the summary chart of confidence along the answer)
    out["top1_along"] = [round(p1, 4) for _, p1, _ in rows]
    out["entropy_along"] = [round(h, 3) for _, _, h in rows]
    mx = L.max(axis=1)
    out["top_logit_range"] = [float(mx.min()), float(mx.max())]
    out["padded_logit_range"] = [float(L[:, REAL:].min()), float(L[:, REAL:].max())]
    out["top1_over_0.99"] = sum(1 for _, p1, _ in rows if p1 > 0.99)
    out["top1_under_0.5"] = sum(1 for _, p1, _ in rows if p1 < 0.5)
    # section 4: min-p 0.1 at token 146 at high temperatures (real vocabulary rows only)
    zz = L[145][:REAL].astype(np.float64)
    out["minp_high_T"] = {str(T): int((zz / T >= zz.max() / T + np.log(0.1)).sum()) for T in (2, 3, 5)}
    # section 9's flipped token: answer token 201 (0-based 200), " can" (646) against " often" (3545), in this full-logit run
    out["flip_logits"] = {"t": 200, "can": float(L[200][646]), "often": float(L[200][3545])}
    json.dump(out, open(os.path.join(HERE, "..", "out", "l2_exact.json"), "w"), indent=1, ensure_ascii=False)
    print("wrote out/l2_exact.json", list(out["positions"]))
