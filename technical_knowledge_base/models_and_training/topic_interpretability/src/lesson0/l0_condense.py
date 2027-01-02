"""l0_condense.py: condense l0_measure.py's outputs (kept outside the repo, ~/kb_data/interp/l0/) into small files in out/.
Usage: python3 l0_condense.py <measure.json> <out/name.json>
Positions are grouped by role (the prompt is "<|endoftext|> <name pieces> lives in the town of"):
  eot, name (every piece but the last), name_last, lives, in, the, town, of (the last position).
For each role and block b (0: before any block, then after blocks 1..6): the mean share over pairs (and the median), for the
real patch, the control share, and the control's P(own town) ratio; the same by rung for name_last and the last position;
accuracy by rung and template; the lens's first top-1 block by rung; attention summaries; p1 in full."""
import json, statistics, sys
d = json.load(open(sys.argv[1]))
ROLES = ["eot", "name", "name_last", "lives", "in", "the", "town", "of"]


def roles(n, name_last):
    # n tokens: 0 is eot, 1..name_last are the name's pieces, then the five template words
    r = ["eot"] + ["name"] * (name_last - 1) + ["name_last"] + ["lives", "in", "the", "town", "of"]
    assert len(r) == n, (n, name_last, r)
    return r


def agg(rows, key, by=None):
    out = {}
    for role in ROLES:
        per_b = []
        for b in range(len(next(r for r in rows if key in r)[key])) if any(key in r for r in rows) else []:
            vals = []
            for r in rows:
                if key not in r: continue
                rl = roles(r["n"], r["name_last"])
                v = [r[key][b][t] for t in range(r["n"]) if rl[t] == role]
                if v: vals.append(sum(v) / len(v))
            per_b.append(dict(mean=round(statistics.fmean(vals), 4), median=round(statistics.median(vals), 4), n=len(vals)) if vals else None)
        out[role] = per_b
    return out


P = d["patch"]
res = dict(ckpt=d["ckpt"], seconds=d.get("seconds"), n_right=d["n_right"], acc=d["acc"], first_top1=d["first_top1"], n_pairs=len(P),
           n_ctl=sum(1 for r in P if "ctl_share" in r),
           real=agg(P, "share"), ctl=agg(P, "ctl_share"),
           name_all={k: [round(statistics.fmean(r[k][b] for r in P if k in r), 4) for b in range(len(P[0]["share_name_all"]))] if P else None
                     for k in ("share_name_all", "ctl_share_name_all", "ctl_own_name_all")},
           name_all_by_rung={str(g): [round(statistics.fmean(r["share_name_all"][b] for r in P if r["rung"] == g), 4) for b in range(len(P[0]["share_name_all"]))]
                             for g in sorted({r["rung"] for r in P})},
           p_clean=statistics.fmean(r["p_clean"] for r in P) if P else None,
           p_corr=statistics.fmean(r["p_corr"] for r in P) if P else None,
           by_rung={str(g): dict(n=sum(1 for r in P if r["rung"] == g),
                                 name_last=[x and x["mean"] for x in agg([r for r in P if r["rung"] == g], "share")["name_last"]],
                                 of=[x and x["mean"] for x in agg([r for r in P if r["rung"] == g], "share")["of"]])
                    for g in sorted({r["rung"] for r in P})},
           attn=d["attn"],
           lens_median_by_rung={})
# v2: the best single piece of the name per pair (the largest share any one piece restores), per block; the share of pairs
# with a piece at 0.3 or more after some block; the same-town donor's tail (per pair); the untrained P (shares undefined).
def best_piece(r, b): return max(r["share"][b][1:1 + r["name_last"]])
NBk = len(P[0]["share"]) if P else 0
res["best_piece"] = [round(statistics.fmean(best_piece(r, b) for r in P), 4) for b in range(NBk)] if P else None
res["best_piece_ge03"] = round(statistics.fmean(1.0 if max(best_piece(r, b) for b in range(1, NBk - 1)) >= 0.3 else 0.0 for r in P), 4) if P else None
res["best_piece_is_first"] = round(statistics.fmean(1.0 if max(range(1, 1 + r["name_last"]), key=lambda t: max(r["share"][b][t] for b in range(NBk - 1))) == 1 else 0.0 for r in P), 4) if P else None
CT = [r for r in P if "ctl_share_name_all" in r]
res["ctl_tail"] = dict(n=len(CT), over01=sum(1 for r in CT if max(r["ctl_share_name_all"][:NBk - 1]) > 0.1),
                       max=round(max((max(r["ctl_share_name_all"][:NBk - 1]) for r in CT), default=0), 4),
                       median_of_max=round(statistics.median(max(r["ctl_share_name_all"][:NBk - 1]) for r in CT), 4) if CT else None)
res["p_max_pair"] = max(max(r["p_clean"], r["p_corr"]) for r in P) if P else None
res["p_clean_median"] = statistics.median(r["p_clean"] for r in P) if P else None
res["p_corr_median"] = statistics.median(r["p_corr"] for r in P) if P else None
res["pfirst_clean"] = round(statistics.fmean(r["pfirst_clean"] for r in P), 6) if P and "pfirst_clean" in P[0] else None
# the lens: median rank after each block over people answered right, by rung
right = {int(pid) for pid, ok, _ in d["acc_tpl"]["0"] if ok}
import collections
ppl = collections.defaultdict(list)
for pid, ranks in d["lens"].items():
    if int(pid) in right: ppl["all"].append(ranks)
res["lens_median"] = [statistics.median(r[b] for r in ppl["all"]) for b in range(len(ppl["all"][0]))] if ppl["all"] else None
if "p1" in d:
    p1 = d["p1"]; pr = next((r for r in P if r["c"] == p1["id"]), None)
    res["p1"] = dict(p1, pair=pr)
json.dump(res, open(sys.argv[2], "w"), separators=(",", ":"))
print("wrote", sys.argv[2], "pairs", len(P))
