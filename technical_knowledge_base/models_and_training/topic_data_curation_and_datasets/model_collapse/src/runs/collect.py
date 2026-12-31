"""Collect lesson 15's run outputs into ../data/runs.json (CPU; works on partial results).
Per training run: the world bench's final numbers (result.json: bits per byte on C4 100 domains, Wikipedia, FineWeb-Edu;
the seven tests' accuracy) and measure.json (held-out FineWeb rows: bits per byte, rare mass, bits at rare and common positions).
Per corpus (real0 and every sampled corpus): tokens, documents, mean document length in tokens, share of tokens in the rare
set, distinct vocabulary entries used, the mean length with documents capped at 1,024 tokens as sampling caps them and the
share of documents at that cap (the length drift is built into sampling: section 4), and the first 300 characters of its
first 4 documents that are not harmful ads (for the page, masked by hand). Corpus statistics and real-token counts
are computed by gen.py as soon as each exists (corpus_stats, real_read), so corpora and checkpoints can be deleted."""
import json, glob, re
from common import *

HERE = os.path.dirname(os.path.abspath(__file__))
BLOCK = re.compile(r"booter|stresser|ddos", re.I)
STATS = os.path.join(ROOT, "corpstats")


def real_read(recipe, data_seed, tokens):
    """Real tokens a run read: replay the world's tokens.stream order (seeded permutation of documents, reshuffled each
    pass); pools are written real0 first, so a document index below real0's count is real."""
    nreal = len(np.fromfile(tok("real0", "idx"), dtype=np.int64)) - 1
    starts = np.fromfile(tok(recipe, "idx"), dtype=np.int64)
    n_real_docs = nreal if recipe.startswith(("real0", "pool", "sub_pool", "acc_pool")) else 0
    rng, have, got, need = np.random.default_rng(data_seed), 0, 0, tokens + 1
    while have < need:
        for d in rng.permutation(len(starts) - 1):
            ln = int(min(starts[d + 1] - starts[d], need - have)); have += ln
            if d < n_real_docs: got += ln
            if have >= need: break
    return got


def corpus_stats(name):
    """Statistics of one corpus, cached in $DC_WORLD/corpstats/<name>.json so the corpus itself can be deleted."""
    f = os.path.join(STATS, name + ".json")
    if os.path.exists(f): return json.load(open(f))
    import tokenizer as T
    R = json.load(open(os.path.join(HERE, "..", "data", "rare.json"))); rare = np.zeros(16384, bool); rare[R["rare"]] = True
    tk = T.load()
    data, starts = load_tok(name); a = np.array(data); body = a[a != EOT]
    cnt = np.bincount(body, minlength=16384)
    ex, i = [], 0
    while len(ex) < 4 and i < len(starts) - 1:   # excerpts for the page: harmful ads (DDoS "booter" services) are skipped
        t = tk.decode([int(x) for x in a[starts[i]:starts[i + 1] - 1][:120]])[:300]; i += 1
        if not BLOCK.search(t): ex.append(t)
    ln = np.diff(starts)   # document lengths, end token included; sampling caps a document at 1,024 tokens + the end token
    st = dict(tokens=int(len(a)), docs=int(len(starts) - 1), mean_len=float(len(a) / (len(starts) - 1)),
              mean_len_capped=float(np.minimum(ln, 1025).mean()), at_cap=float((ln >= 1025).mean()),
              rare_share=float(cnt[rare].sum() / cnt.sum()), types_used=int((cnt > 0).sum()), examples=ex)
    os.makedirs(STATS, exist_ok=True); json.dump(st, open(f, "w")); return st


if __name__ == "__main__":
    import gen
    out = dict(budget=BUDGET, runs={}, corpora={}, jobs=[])
    for j in gen.J:
        if j[0] != "train": continue
        d = os.path.join(ROOT, "runs", j[1])
        if not os.path.exists(os.path.join(d, "measure.json")): continue
        r = json.load(open(os.path.join(d, "result.json"))); m = json.load(open(os.path.join(d, "measure.json")))
        f = r["final"]
        rt = m["real_tokens"] if "real_tokens" in m else real_read(j[2], r["data_seed"], r["tokens"])
        out["runs"][j[1]] = dict(recipe=j[2], tokens=r["tokens"], steps=r["steps"], seed=r["seed"], epochs=r["epochs"],
                                 train_seconds=r["train_seconds"], real_tokens=rt, real_share=rt / (r["tokens"] + 1),
                                 **{k: f[k] for k in f if k.startswith("bpb_") or k.endswith("_acc")},
                                 **{k: m[k] for k in ("bpb_heldout", "rare_mass", "bits_rare", "bits_common", "rare_share_true")})
    for name in ["real0"] + [j[2] for j in gen.J if j[0] == "sample"]:
        if os.path.exists(os.path.join(STATS, name + ".json")) or os.path.exists(tok(name, "idx")):
            out["corpora"][name] = corpus_stats(name)
    if os.path.exists(os.path.join(ROOT, "jobs.jsonl")):
        out["jobs"] = [json.loads(l) for l in open(os.path.join(ROOT, "jobs.jsonl"))]
    json.dump(out, open(os.path.join(HERE, "..", "data", "runs.json"), "w"), indent=0)
    print(len(out["runs"]), "runs,", len(out["corpora"]), "corpora")
