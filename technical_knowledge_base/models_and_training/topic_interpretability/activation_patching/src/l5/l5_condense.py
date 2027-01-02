"""l5_condense.py: condenses one l5_patch.py output (raw log-probabilities per pair) into the numbers the page uses.
Usage: python3 l5_condense.py <raw.json> <out.json>
Shares. For a metric M (LD = lc - lr, or P = exp(lc)): share = (M_patched - M_corrupted) / (M_clean - M_corrupted).
  denoising: the patch goes into the corrupted run; the share is how much of the clean answer it brings back ("restored").
  noising: the patch goes into the clean run; we report 1 - share, how much of the clean answer it takes away ("lost").
Positions are put on one grid for every prompt (names have 4 to 10 pieces): the start token, the name's first piece, its
middle pieces (mean of their shares), its last piece, " lives", " in", " the", " town", " of".
Gaussian noise: share = (P_restored - P_noised) / (P_clean - P_noised), P averaged over the 5 noise draws first.
Means are over pairs; "best piece" is, per pair, the largest share among the name's pieces, then the mean over pairs."""
import json, math, sys
from statistics import mean
raw = json.load(open(sys.argv[1]))
COLS = ["bos", "first", "middle", "last", "lives", "in", "the", "town", "of"]


def align(grid, nm):
    """grid: rows x n (n = 1 + nm + 5) -> rows x 9 (middle: mean of pieces 2 .. nm-1)"""
    out = []
    for row in grid:
        mid = row[2:nm] if nm > 2 else [float("nan")]
        out.append([row[0], row[1], mean(mid), row[nm]] + row[nm + 1:nm + 6])
    return out


def shares(rows2, clean, corr, lost):
    """rows2: list of [lc, lr] -> (LD share list, P share list)"""
    LDc, LDr = clean[0] - clean[1], corr[0] - corr[1]; Pc, Pr = math.exp(clean[0]), math.exp(corr[0])
    ld = [((a - b) - LDr) / (LDc - LDr) for a, b in rows2]; p = [(math.exp(a) - Pr) / (Pc - Pr) for a, b in rows2]
    if lost: ld = [1 - x for x in ld]; p = [1 - x for x in p]
    return ld, p


def grid_mean(gs):
    R, C = len(gs[0]), len(gs[0][0])
    return [[round(mean(g[r][c] for g in gs if not math.isnan(g[r][c])), 4) for c in range(C)] for r in range(R)]


acc = {}
page = None
by_rung = {}
for row in raw["res"]:
    n, nm = row["n"], row["nm"]; cl, co = row["clean"], row["corr"]
    rec = {}
    for d in ("denoise", "noise"):
        lost = d == "noise"; g = row[d]
        for key, R in (("resid", 7), ("attn1", 6), ("attn3", 6), ("mlp1", 6), ("mlp3", 6)):
            ld, p = shares(g[key], cl, co, lost)
            for mname, v in (("ld", ld), ("p", p)):
                full = [v[r * n:(r + 1) * n] for r in range(R)]
                acc.setdefault(f"{d}_{key}_{mname}", []).append(align(full, nm))
                if key == "resid":
                    rec[f"{d}_{mname}_best"] = [max(full[r][1:1 + nm]) for r in range(R)]
                    acc.setdefault(f"{d}_resid_{mname}_best", []).append([[x] for x in rec[f"{d}_{mname}_best"]])
                if row["c"] == 3 and key == "resid": rec[f"page_{d}_{mname}"] = [[round(x, 4) for x in r_] for r_ in full]
        for key in ("name", "path"):
            ld, p = shares(g[key], cl, co, lost)
            acc.setdefault(f"{d}_{key}_ld", []).append([[x] for x in ld]); acc.setdefault(f"{d}_{key}_p", []).append([[x] for x in p])
            rec[f"{d}_{key}_ld"] = ld; rec[f"{d}_{key}_p"] = p
    if "gn" in row:
        gn = row["gn"]; Pc = math.exp(cl[0]); Pb = gn["base_p"]
        acc.setdefault("gn_base_p", []).append([[Pb]]); acc.setdefault("gn_clean_p", []).append([[Pc]])
        for key, R in (("resid", 7), ("attn1", 6), ("attn3", 6), ("mlp1", 6), ("mlp3", 6)):
            flat = [x for r_ in gn[key + "_p"] for x in r_]
            sh = [(x - Pb) / (Pc - Pb) for x in flat]
            full = [sh[r * n:(r + 1) * n] for r in range(R)]
            acc.setdefault(f"gn_{key}_p", []).append(align(full, nm))
            if key == "resid": acc.setdefault("gn_resid_p_best", []).append([[max(full[r][1:1 + nm])] for r in range(R)])
            if row["c"] == 3: rec[f"page_gn_{key}_p"] = [[round(x, 4) for x in r_] for r_ in full]
    acc.setdefault("clean_ld", []).append([[cl[0] - cl[1]]]); acc.setdefault("corr_ld", []).append([[co[0] - co[1]]])
    acc.setdefault("clean_p", []).append([[math.exp(cl[0])]]); acc.setdefault("corr_p", []).append([[math.exp(co[0])]])
    by_rung.setdefault(row["rung"], []).append(rec)
    if row["c"] == 3:
        page = dict(c=3, r=row["r"], n=n, nm=nm, clean=cl, corr=co, **{k: v for k, v in rec.items()})
out = dict(n_pairs=len(raw["res"]), n_right=raw["n_right"], rung_right=raw["rung_right"], nu=raw.get("nu"), cols=COLS,
           mean={k: grid_mean(v) for k, v in acc.items()}, page=page,
           rung={str(r): dict(n=len(v), **{f"{d}_name_p_b3": round(mean(x[f"{d}_name_p"][3] for x in v), 4) for d in ("denoise", "noise")},
                                 **{f"{d}_best_p_b3": round(mean(x[f"{d}_p_best"][3] for x in v), 4) for d in ("denoise", "noise")},
                                 **{f"{d}_name_ld_b3": round(mean(x[f"{d}_name_ld"][3] for x in v), 4) for d in ("denoise", "noise")},
                                 **{f"{d}_best_ld_b{b}": round(mean(x[f"{d}_ld_best"][b] for x in v), 4) for d in ("denoise", "noise") for b in range(7)})
                 for r, v in sorted(by_rung.items())})
json.dump(out, open(sys.argv[2], "w"), separators=(",", ":"))
print("pairs", out["n_pairs"], "rungs", {r: v["n"] for r, v in out["rung"].items()})
