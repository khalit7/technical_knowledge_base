"""Lesson 9's injected recipes: the first pipeline without quality, on WET text (the world's tok/first_wet), cut to exactly
one run's worth of tokens, plus copies of ARC-Easy test items.
ARC-Easy's 2,376 items are split by index k: k % 4 == 3 verbatim (V), 1 paraphrased (P), 2 translated into French (T),
0 clean (C, never inserted). Level r inserts r copies of each V, P and T item, each copy its own document:
  V: "Question: <q>\nAnswer: <a>"  (the item exactly as sparrow is tested on it, with the right answer)
  P: the labeller's paraphrase of that text;  T: the labeller's French translation  (gen/gen.json, made by gen.py)
Base pages: first_wet's documents in a fixed random order (seed 9), taken until base + copies reach the run's
159,973,377 tokens (4,882 steps x 32 x 1,024 + 1), so a run reads every document once (one epoch, nothing repeated).
Writes $DC_WORLD/tok/l9_r<r>.bin/.idx and l9_r<r>.json (which document is which copy; which a run with seed s read).
usage: recipes_l9.py <r> [<r> ...]      (r = 0 needs no gen.json)"""
import sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items as I
W = os.path.expanduser("~/tech_knowledge_base/technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/src/world")
sys.path.insert(0, W)
import tokenizer as T, eval as E
SRC = os.path.expanduser("~/kb_data/data/world/tok/first_wet")
DST = os.path.expanduser("~/kb_data/data/l9/w/tok")
GEN = os.path.expanduser("~/kb_data/data/l9/gen/gen.json")
NEED = 4882 * 32 * 1024 + 1
GROUP = {3: "V", 1: "P", 2: "T", 0: "C"}


def copies():
    its = E.items("arc_easy")
    v = {k: c + e[r] for k, (c, e, r) in enumerate(its) if k % 4 == 3}
    g = json.load(open(GEN)) if os.path.exists(GEN) else {}
    p = {int(k): x for k, x in g.get("paraphrase", {}).items()}; t = {int(k): x for k, x in g.get("translate", {}).items()}
    return v, p, t


def stream_read(starts, n_docs, seed):
    """Which documents tokens.stream(seed) reads in full or in part: it walks one permutation until NEED tokens."""
    perm = np.random.default_rng(seed).permutation(n_docs); lens = np.diff(starts)[perm]; cum = np.cumsum(lens)
    last = int(np.searchsorted(cum, NEED))            # index in perm of the document that crosses NEED
    read = np.zeros(n_docs, np.int8); read[perm[:last]] = 2; read[perm[last]] = 1      # 2 whole, 1 cut short
    return read, int(cum[-1])


def build(r):
    data = np.memmap(SRC + ".bin", dtype=np.uint16, mode="r"); starts = np.fromfile(SRC + ".idx", dtype=np.int64)
    tok = T.load(); v, p, t = copies()
    if r > 0: assert len(p) >= 585 and len(t) >= 585, "gen.json missing or incomplete"   # items whose copy failed get none (listed in gen.json "failed")
    inj, meta = [], []
    for grp, src in (("V", v), ("P", p), ("T", t)):
        for k in sorted(src):
            ids = tok.encode(src[k]).ids + [T.EOT]
            for c in range(r): inj.append(ids); meta.append([grp, k, c])
    inj_tok = sum(map(len, inj))
    order = np.random.default_rng(9).permutation(len(starts) - 1); lens = np.diff(starts)
    cum = np.cumsum(lens[order]); nb = int(np.searchsorted(cum, NEED - inj_tok)) + 1
    base = order[:nb]
    name = os.path.join(DST, f"l9_r{r}"); idx = [0]
    with open(name + ".bin.part", "wb") as f:
        for d in base:
            piece = np.asarray(data[starts[d]:starts[d + 1]]); piece.tofile(f); idx.append(idx[-1] + len(piece))
        for ids in inj:
            np.array(ids, np.uint16).tofile(f); idx.append(idx[-1] + len(ids))
    np.array(idx, np.int64).tofile(name + ".idx"); os.replace(name + ".bin.part", name + ".bin")
    total = idx[-1]; assert total >= NEED, (total, NEED)
    info = dict(r=r, base_docs=nb, base_tokens=int(cum[nb - 1]), injected_docs=len(inj), injected_tokens=inj_tok, total_tokens=total,
                need=NEED, first_injected=nb, copies=meta, read={})
    for s in (0, 1):
        read, tot = stream_read(np.array(idx), len(idx) - 1, s)
        ri = read[nb:]
        info["read"][str(s)] = dict(injected_whole=int((ri == 2).sum()), injected_cut=int((ri == 1).sum()), injected_unread=int((ri == 0).sum()),
                                    base_unread=int((read[:nb] == 0).sum()), flags=ri.tolist())
    json.dump(info, open(name + ".json", "w"))
    print(json.dumps({k: v for k, v in info.items() if k not in ("copies", "read")}), {s: {k: v for k, v in x.items() if k != "flags"} for s, x in info["read"].items()})


if __name__ == "__main__":
    for r in sys.argv[1:]: build(int(r))
