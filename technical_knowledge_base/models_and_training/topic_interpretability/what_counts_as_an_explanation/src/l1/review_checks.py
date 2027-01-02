"""review_checks.py: lesson 1's follow-up measurements on magpie, asked for by the lesson's first review.

Reuses magpie_checks.py's prompts, hooks and mean ablation (same code, new draws). Measured:
 1 heads on four draws of 600 prompts (draw seeds 7, the lesson's, and 9, 10, 11): every head's mean-ablation drop and its
   attention from the last token to the indirect object; per draw the candidate (most attention to the IO), its rank by drop,
   the top head by drop, the Spearman rank correlation of attention against drop over the 36 heads with a two-sided
   permutation p-value (10,000 shuffles), the Pearson correlation, and the rank by drop of the most-attending head.
   Also: how many of the 20 random heads (magpie_checks.py's fixed draw) the candidate beats, on the lesson's draw.
 2 behaviour on a second draw of the four sets (seeds 21 to 24), trained and untrained magpie.
 3 verbatim overlap: share of each test set's prompts that occur word for word among magpie's indirect-object training
   documents (the world's gen.bin, part 3; a document is the prompt, " <answer>", "." and the end token).
Usage: python review_checks.py (CPU, 8 threads; world venv). Writes out/review_checks.json."""
import json, os, random, sys
_ARGS = sys.argv[1:]; sys.argv = [sys.argv[0]]
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import numpy as np, torch
import magpie_checks as C
DEV = os.environ.get("DEVICE", "cpu")             # the review run used DEVICE=cuda (one card); CPU gives the same numbers, slowly
torch.set_default_device(DEV)

def perm_p(a, b, n=10000, seed=0):
    rs = np.random.default_rng(seed); r0 = C.spearman(a, b)
    hits = sum(abs(C.spearman(a, rs.permutation(b))) >= abs(r0) - 1e-12 for _ in range(n))
    return (hits + 1) / (n + 1)

def main():
    R = {"heads": {}, "behaviour_draw2": {}, "overlap": {}}
    draws = {d: C.make(600, C.GC.IOI_TRAIN_T, C.N_TRAIN, d) for d in (7, 9, 10, 11)}
    sets2 = dict(trained=C.make(1000, C.GC.IOI_TRAIN_T, C.N_TRAIN, 21), held_templates=C.make(1000, C.GC.IOI_HELD_T, C.N_TRAIN, 22),
                 held_names=C.make(1000, C.GC.IOI_TRAIN_T, C.N_HELD, 23), held_both=C.make(1000, C.GC.IOI_HELD_T, C.N_HELD, 24))
    for seed in C.SEEDS:
        m = C.MM.load(C.ckpt(seed, True)).to(DEV)
        out = {}
        for d, ps in draws.items():
            att, _, drop, base = C.head_stats(m, ps)
            a, dr = att.ravel(), drop.ravel()
            ci = int(a.argmax()); ti = int(dr.argmax())
            rank = lambda i: int((dr > dr[i]).sum()) + 1
            out[str(d)] = dict(base=base, drop=dr.round(4).tolist(), att=a.round(4).tolist(),
                               candidate=f"{ci//6}.{ci%6}", candidate_drop=float(dr[ci]), candidate_rank=rank(ci),
                               top=f"{ti//6}.{ti%6}", top_drop=float(dr[ti]), spearman=C.spearman(a, dr), spearman_p=perm_p(a, dr),
                               pearson=float(np.corrcoef(a, dr)[0, 1]),
                               sorted_drops=sorted([(f"{i//6}.{i%6}", round(float(dr[i]), 3)) for i in range(36)], key=lambda t: -t[1])[:4])
            if d == 7:
                others = [(x, y) for x in range(6) for y in range(6) if x * 6 + y != ci]
                rnd = random.Random(100 + seed).sample(others, 20)
                out[str(d)]["candidate_beats_random"] = int(sum(dr[ci] > dr[x * 6 + y] for x, y in rnd))
            print(seed, d, {k: v for k, v in out[str(d)].items() if k not in ("drop", "att")}, flush=True)
        R["heads"][f"seed{seed}"] = out
        for final in (True, False):
            mm = m if final else C.MM.load(C.ckpt(seed, False)).to(DEV)
            R["behaviour_draw2"][f"seed{seed}_" + ("trained" if final else "untrained")] = {k: C.beh(mm, v) for k, v in sets2.items()}
        print(seed, "behaviour draw 2", json.dumps(R["behaviour_draw2"][f"seed{seed}_trained"])[:300], flush=True)
    # verbatim overlap with the indirect-object training documents
    D = os.path.join(C.IT, "magpie", "data")
    arr = np.fromfile(os.path.join(D, "gen.bin"), dtype=np.uint16); off = np.load(os.path.join(D, "gen_off.npy")); part = np.load(os.path.join(D, "gen_part.npy"))
    ends = np.append(off[1:], len(arr)); seen = {tuple(arr[off[i]:ends[i] - 3].tolist()) for i in np.where(part == 3)[0]}
    R["overlap"]["ioi_documents"] = int((part == 3).sum())
    for name, ps in (("trained_draw1", C.make(1000, C.GC.IOI_TRAIN_T, C.N_TRAIN, 1)), ("trained_draw2", sets2["trained"]),
                     ("held_templates_draw1", C.make(1000, C.GC.IOI_HELD_T, C.N_TRAIN, 2)), ("heads_draw7", draws[7])):
        R["overlap"][name] = float(np.mean([tuple(p["ids"]) in seen for p in ps]))
    print("overlap", R["overlap"])
    json.dump(R, open(os.path.join(H, "out", "review_checks.json"), "w"), indent=1)

def groups():
    """the batch sizes of the lesson's 600-prompt draw (seed 7): prompts of one frame, over which mean ablation averages."""
    g = sorted(len(i) for i in C.batches(C.make(600, C.GC.IOI_TRAIN_T, C.N_TRAIN, 7)))
    p = os.path.join(H, "out", "review_checks.json"); R = json.load(open(p)); R["mean_groups_draw7"] = g; json.dump(R, open(p, "w"), indent=1)
    print(g)

if __name__ == "__main__":
    if "--groups" in _ARGS or os.environ.get("GROUPS_ONLY"): groups()
    else: main(); groups()
