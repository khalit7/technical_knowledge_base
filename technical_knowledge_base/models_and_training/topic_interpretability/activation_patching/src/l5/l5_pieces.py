"""l5_pieces.py: per-piece detail behind sections 2 to 4 (review round 1). Reads the raw l5_patch.py outputs.
Usage: python3 l5_pieces.py <raw s0.json> <raw s1.json> <raw s2.json> <out.json>
Per seed, after block 3 (and before block 1), shares of P(clean town) by single name pieces:
  noise lost by the first piece, the last piece, a middle piece (mean over pairs); how many of a pair's pieces lose more
  than half; in what fraction of pairs the piece that restores most (denoising) is the piece whose loss hurts most (noising).
Shares as l5_condense.py: (M_patched - M_corrupted) / (M_clean - M_corrupted); noising reports 1 - share."""
import json, math, sys
from statistics import mean, median
OUT = {}
for s, f in enumerate(sys.argv[1:4]):
    raw = json.load(open(f)); o = dict(n_right=raw["n_right"], n_pairs=len(raw["res"]))
    for b in (0, 3):
        first, last, midv, nbig, same_p, same_ld, npieces = [], [], [], [], [], [], []
        for row in raw["res"]:
            n, nm = row["n"], row["nm"]; cl, co = row["clean"], row["corr"]
            Pc, Pr = math.exp(cl[0]), math.exp(co[0]); LDc, LDr = cl[0] - cl[1], co[0] - co[1]
            def sh(rows, lost, ld=False):
                v = [(((a - bb) - LDr) / (LDc - LDr)) if ld else (math.exp(a) - Pr) / (Pc - Pr) for a, bb in rows]
                return [1 - x for x in v] if lost else v
            cells = lambda d: row[d]["resid"][b * n + 1: b * n + 1 + nm]
            lo = sh(cells("noise"), True); re = sh(cells("denoise"), False)
            lo_ld = sh(cells("noise"), True, True); re_ld = sh(cells("denoise"), False, True)
            first.append(lo[0]); last.append(lo[-1]); midv += lo[1:-1]; nbig.append(sum(x > 0.5 for x in lo)); npieces.append(nm)
            same_p.append(lo.index(max(lo)) == re.index(max(re))); same_ld.append(lo_ld.index(max(lo_ld)) == re_ld.index(max(re_ld)))
        o[f"b{b}"] = dict(noise_first=round(mean(first), 4), noise_last=round(mean(last), 4), noise_middle=round(mean(midv), 4),
                          big_median=median(nbig), big_1or2=round(mean(1 <= x <= 2 for x in nbig), 4), big_0=round(mean(x == 0 for x in nbig), 4),
                          big_max=max(nbig), same_best_p=round(mean(same_p), 4), same_best_ld=round(mean(same_ld), 4),
                          pieces_min=min(npieces), pieces_max=max(npieces))
    OUT[s] = o; print(s, o)
json.dump(OUT, open(sys.argv[4], "w"), indent=1)
