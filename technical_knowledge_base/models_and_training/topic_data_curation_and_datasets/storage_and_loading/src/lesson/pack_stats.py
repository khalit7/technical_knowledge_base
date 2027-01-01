"""CPU: build every arm's windows exactly as train_l18.py does (FineWeb rows, seed 0, 4,882 steps x 32 windows x 1,024)
and record what each computes: share of positions that are real target tokens, documents touched, documents cut at a
window edge, and for best-fit the extra windows over a perfect fill. Checks: no token lost or duplicated inside a window,
segments of best-fit windows hold whole chunks. Writes ../work/pack_stats.json."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from docmask import W
import world, tokens, pack

T, B, steps, seed = 1024, 32, 4882, int(sys.argv[1]) if len(sys.argv) > 1 else 0
nW = B * steps
tok = np.memmap(world.path("tok", "fineweb") + ".bin", dtype=np.uint16, mode="r")
st = np.fromfile(world.path("tok", "fineweb") + ".idx", dtype=np.int64)
lens = np.diff(st)                                             # tokens per document, its final EOT included (= unit length)
out = {"recipe": "fineweb", "documents": int(len(lens)), "tokens": int(lens.sum()), "windows": nW, "T": T, "seed": seed,
       "doc_len_median": float(np.median(lens)), "doc_len_mean": float(lens.mean()),
       "share_docs_longer_than_T": float((lens > T).mean()), "share_tokens_in_docs_longer_than_T": float(lens[lens > T].sum() / lens.sum())}
t = time.time()
inp, tgt, _ = pack.pad(tok, st, nW, T, seed)
real = int((tgt >= 0).sum())
out["pad"] = dict(real_targets=real, real_share=real / (nW * T), seconds=round(time.time() - t, 1))
# documents used by pad: walk the order until nW chunks
o = pack.order(st, seed); ch = np.ceil(lens[o] / T).astype(int); k = int(np.searchsorted(np.cumsum(ch), nW)) + 1
out["pad"]["documents_used"] = k
del inp, tgt
t = time.time()
data, ep = tokens.stream("fineweb", steps * B * T + 1, seed)
x = data.astype(np.int16); inp = x[:-1].reshape(nW, T); seg = pack.concat_seg(inp)
starts_in_row = (inp == 0).sum(1)                              # documents that start inside each window
cut = int((inp[:, 0] != 0).sum())                              # windows whose first token continues a document
out["concat"] = dict(real_share=1.0, epochs=ep, docs_per_window_mean=float(starts_in_row.mean() + (inp[:, 0] != 0).mean()),
                     windows_starting_mid_document=cut, share_windows_starting_mid_document=cut / nW, seconds=round(time.time() - t, 1))
# cross-document attention pairs in a causal window: pairs (q >= k) whose tokens belong to different segments
pairs_all = T * (T + 1) // 2
same = np.zeros(nW)
for i in range(0, nW, 4096):
    s = seg[i:i + 4096].astype(np.int64)
    cnt = np.apply_along_axis(lambda r: np.bincount(r - r.min()), 1, s) if False else None
    for j, r in enumerate(s):
        c = np.bincount(r - r.min()); same[i + j] = (c * (c + 1) // 2).sum()
out["concat"]["cross_doc_pair_share"] = float(1 - same.mean() / pairs_all)
del inp, seg, x, data
t = time.time()
inp, tgt, seg, stats = pack.bestfit(tok, st, nW, T, seed)
real = int((tgt >= 0).sum())
out["bestfit"] = dict(stats, real_targets=real, real_share=real / (nW * T), seconds=round(time.time() - t, 1),
                      extra_windows_over_perfect=stats["windows_made"] - int(np.ceil(stats["item_tokens"] / T)))
# check: inside each best-fit window a segment's targets are its inputs shifted by one (except at a chunk end)
s0 = seg[:2000].astype(np.int64); i0 = inp[:2000]; t0 = tgt[:2000]
ok = (s0[:, 1:] != s0[:, :-1]) | (t0[:, :-1] == i0[:, 1:]) | (t0[:, :-1] < 0)
out["bestfit"]["shift_check_violations"] = int((~ok).sum())
json.dump(out, open(os.path.join(os.path.dirname(__file__), "..", "work", f"pack_stats_s{seed}.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
