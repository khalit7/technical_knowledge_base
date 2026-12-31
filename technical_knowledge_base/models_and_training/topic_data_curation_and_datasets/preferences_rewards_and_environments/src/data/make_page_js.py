"""Write parts/22_js_rw_data.js (window.RWD, the figures' data) and data/out/rw_facts.json (the numbers quoted in the
Reading text as %%key%%, filled by build.sh) from data/out/judge.json, check.json and manifest.json (stdlib only).
A missing input leaves its keys as PENDING (every %%key%% of the parts gets a value; build.sh counts them).
Counts out of 200 items carry Wilson 95% intervals (binomial; the course's seed-spread noise floor is for training runs
and does not apply). Rounding: decimal half-up, never float round()."""
import json, math, os, pathlib, re
from decimal import Decimal, ROUND_HALF_UP

HERE = pathlib.Path(__file__).resolve().parent
OUT = pathlib.Path(os.environ.get("RW_OUT") or HERE / "out")  # RW_OUT: another folder (dummy data for a layout check)
PARTS = HERE.parent / "parts"


def r(x, d):
    q = Decimal(1).scaleb(-d)
    return str(Decimal(repr(x)).quantize(q, rounding=ROUND_HALF_UP))


def n(x):
    return f"{x:,}"


def pct(a, b, d=0):
    return r(100 * a / b, d) + "%"


def npct(a, b, d=0):
    return f"{n(a)} ({pct(a, b, d)})"


def wilson(k, m, z=1.959964):
    p = k / m; d = 1 + z * z / m; c = p + z * z / (2 * m); h = z * math.sqrt(p * (1 - p) / m + z * z / (4 * m * m))
    return (c - h) / d, (c + h) / d


def ci(k, m):
    lo, hi = wilson(k, m)
    return f"{r(100 * lo, 1)} to {r(100 * hi, 1)}%"


def nci(k, m):
    """'k of m (p%; 95% interval lo to hi%)'"""
    return f"{n(k)} of {n(m)} ({pct(k, m)}; 95% interval {ci(k, m)})"


def load(name):
    p = OUT / name
    return json.load(open(p)) if p.exists() else None


F, D = {}, {}
man = load("manifest.json")
if man:
    F["ties"] = n(man["pairs"]["ties"])
    F["strict"] = n(man["pairs"]["strict"])

J = load("judge.json")
if J:
    D["judge"] = {}
    for tag, k in (("7b", "j7"), ("1.5b", "j1")):
        s = J.get(tag)
        if not s:
            continue
        F[k + "_agree"] = nci(s["agree_both_orders"], s["pairs"])
        F[k + "_dis"] = n(s["disagree_both_orders"])
        F[k + "_flip"] = nci(s["flipped"], s["pairs"])
        F[k + "_first"] = f'{n(s["first_shown_picked"])} of {n(s["calls"])}'
        F[k + "_nov"] = n(s["pairs_dropped_no_verdict"])
        F[k + "_ties"] = n(s["tied_calls"]); F[k + "_tiepairs"] = n(s["pairs_dropped_tie"]); F[k + "_pairs"] = n(s["pairs"])
        F[k + "_near"] = n(s["calls_within"]["0.25"])            # within 0.25: one step for the 7B, two for the 1.5B
        F[k + "_near1"] = n(s["calls_within"]["0.125"])          # within 0.125: one step for the 1.5B
        F[k + "_agree_c"] = f'{n(s["agree_both_orders"])} of {n(s["pairs"])}'
        F[k + "_flip_c"] = f'{n(s["flipped"])} of {n(s["pairs"])} ({pct(s["flipped"], s["pairs"])})'
        F[k + "_flipn"] = n(s["flipped"])
        F[k + "_cons_agree"] = nci(s["agree_both_orders"], s["consistent"])
        F[k + "_first_pct"] = pct(s["first_shown_picked"], s["calls"])
        F[k + "_flipAA"], F[k + "_flipBB"] = n(s["flip_first_both"]), n(s["flip_second_both"])
        F[k + "_flip_p"] = f'{s["flip_sign_test_p"]:.0e}'.replace("e-0", " &times; 10<sup>&minus;").replace("e-", " &times; 10<sup>&minus;") + "</sup>"
        F[k + "_mc_a"], F[k + "_mc_b"] = n(s["len_disc_judge_longer_label_shorter"]), n(s["len_disc_label_longer_judge_shorter"])
        F[k + "_mc_p"] = r(s["len_mcnemar_exact_p"], 4) if s["len_mcnemar_exact_p"] >= 0.001 else f'{s["len_mcnemar_exact_p"]:.1e}'
        fp = J.get(tag + "_fp32")
        if fp:
            F[k + "_fp32_changed"] = n(fp["calls_changed"]); F[k + "_fp32_fromtie"] = n(fp["changed_from_tie"])
            F[k + "_fp32_near"] = n(fp["changed_within_0.25"])
            F[k + "_fp32_flip"] = nci(fp["flipped"], fp["pairs"]); F[k + "_fp32_agree"] = nci(fp["agree_both_orders"], fp["pairs"])
            F[k + "_fp32_first"] = pct(fp["first_shown_picked"], fp["calls"])
            F[k + "_fp32_kept"] = f'{n(fp["kept_flipped"])} of {n(fp["kept_pairs"])}'
            F[k + "_fp32_kept_first"] = f'{n(fp["kept_flip_first"])} against {n(fp["kept_flipped"] - fp["kept_flip_first"])}'
        F[k + "_label_longer"] = f'{n(s["label_longer_among_consistent"])} ({pct(s["label_longer_among_consistent"], s["consistent"])})'
        F[k + "_avg"] = n(s["agree_avg"])
        F[k + "_longer"] = f'{n(s["consistent_prefers_longer"])} of {n(s["consistent"])} ({pct(s["consistent_prefers_longer"], s["consistent"])})'
        bl = s["by_length"]
        F[k + "_agree_longer"] = f'{n(bl["chosen_longer"]["agree_both_orders"])} of {n(bl["chosen_longer"]["pairs"])} ({pct(bl["chosen_longer"]["agree_both_orders"], bl["chosen_longer"]["pairs"])})'
        F[k + "_agree_shorter"] = f'{n(bl["chosen_shorter"]["agree_both_orders"])} of {n(bl["chosen_shorter"]["pairs"])} ({pct(bl["chosen_shorter"]["agree_both_orders"], bl["chosen_shorter"]["pairs"])})'
        g = s["by_gap"]
        F[k + "_gap_big"] = f'{n(g["gap_ge_2"]["agree_both"])} of {n(g["gap_ge_2"]["pairs"])}'
        F[k + "_gap_small"] = f'{n(g["gap_lt_2"]["agree_both"])} of {n(g["gap_lt_2"]["pairs"])}'
        D["judge"][tag] = {key: s[key] for key in ("pairs", "agree_both_orders", "disagree_both_orders", "flipped",
                                                   "first_shown_picked", "consistent", "consistent_prefers_longer")} | {"by_length": bl}
    F["label_longer"] = f'{n(J["label_chosen_longer"])} of {n(J["pairs"])}'
    ex = J.get("examples", {})
    if ex.get("agreed"):
        a = ex["agreed"][0]
        F["pair_sc"], F["pair_sr"] = r(a["score_chosen"], 1), r(a["score_rejected"], 1)
        D["pair"] = {k: a[k] for k in ("prompt", "chosen", "rejected", "score_chosen", "score_rejected")}
    if ex.get("flipped"):
        D["flip"] = ex["flipped"][0]
        F["flip_pa1"] = f'{100 * ex["flipped"][0]["pa1"]:.2f}'.rstrip("0").rstrip(".") + "%"
        F["flip_pa2"] = f'{100 * ex["flipped"][0]["pa2"]:.2f}'.rstrip("0").rstrip(".") + "%"
        F["flip_sc"] = f'{r(ex["flipped"][0]["score_chosen"], 1)} against {r(ex["flipped"][0]["score_rejected"], 1)}'

I = load("inputs.json")
if I:
    F["math_int"], F["math_nonint"] = n(I["math_int"]), n(I["math_nonint"])
    F["label_longer"] = f'{n(I["label_chosen_longer"])} of {n(I["pairs"])} ({pct(I["label_chosen_longer"], I["pairs"], 1)})'
    F["label_longer_ci"] = ci(I["label_chosen_longer"], I["pairs"])
    F["judge_max_tokens"] = n(max(I[k]["max"] for k in I if k.startswith("judge_tokens_")))

C = load("check.json")
if C:
    N = C["n_answers"]
    F["n_answers"] = n(N)
    a = C["acc_all"]
    F["acc_m"], F["acc_e"], F["acc_n"] = npct(a["m"], N), npct(a["e"], N), npct(a["n"], N)

    def dis(src):
        p = C["pat_" + src]
        return sum(v for k, v in p.items() if k not in ("000", "111"))
    F["dis_all"] = npct(dis("all"), N)
    F["dis_dapo"] = npct(dis("dapo"), C["acc_dapo"]["total"])
    F["dis_math"] = npct(dis("math"), C["acc_math"]["total"])
    for src, key in (("math_int", "dis_int"), ("math_nonint", "dis_nonint")):
        x = C["norm_" + src]
        F[key] = (f'{n(x["disagree"])} of {n(x["accepted_any"])} accepted answers ({pct(x["disagree"], x["accepted_any"])}; 95% interval '
                  f'{ci(x["disagree"], x["accepted_any"])})' if x["disagree"] < x["accepted_any"] else
                  f'{n(x["disagree"])} of {n(x["accepted_any"])}, all of them by construction (the last-number checker cannot accept such a label)')
        F[key.replace("dis_", "dis_p_")] = f'{n(x["prompts_disagree_em"])} of {n(x["prompts_accepted_em"])} prompts'
        F[key.replace("dis_", "dis_em_")] = (f'{n(x["disagree_em"])} of {n(x["accepted_em"])} ({pct(x["disagree_em"], x["accepted_em"])}; 95% interval '
                                             f'{ci(x["disagree_em"], x["accepted_em"])})' if x["accepted_em"] else "none")
        F[key.replace("dis_", "dis_emc_")] = f'{n(x["disagree_em"])} of {n(x["accepted_em"])}'
        F[key.replace("dis_", "acc_em_")] = n(x["accepted_em"]); F[key.replace("dis_", "dis_d_")] = n(x["disagree_em"])
    F["int_lastonly"] = n(C["pat_math_int"].get("001", 0))
    D["patterns"] = {k: C["pat_" + k] for k in ("dapo", "math_int", "math_nonint")}
    F["truncated"] = n(C["truncated"])
    F["no_boxed"] = n(C["no_boxed"])
    pm = C["passes_m"]
    zero, allr = pm["0"], pm["8"]
    F["p_zero"], F["p_all"], F["p_dead"] = n(zero), n(allr), n(zero + allr)
    F["p_dead_pct"] = f"{pct(zero + allr, 200)}; 95% interval {ci(zero + allr, 200)}"
    F["p_zero_dapo"] = n(C["passes_m_dapo"]["0"])
    F["p_zero_math"] = n(C["passes_m_math"]["0"])
    F["p_all_math"] = n(C["passes_m_math"]["8"])
    fl = C["filters"]
    F["f_dapo"], F["f_olmo"], F["f_olmo_rm"] = n(fl["dapo_keep_0_lt_p_lt_1"]), n(fl["olmo3_keep_p_le_5of8"]), n(fl["olmo3_removed"])
    mv = C["bucket_mv_to_exact"]
    F["f_moved_zero"] = n(mv.get("mid>0", 0) + mv.get("8>0", 0))
    G = C["groups"]
    mixed = sorted((k for k in G if k not in ("0", "8")), key=lambda k: (abs(int(k) - 3), int(k)))
    if mixed:
        g = G[mixed[0]]
        k = sum(g["r"])
        F["g_r"] = ", ".join(str(x) for x in g["r"])
        F["g_src"] = "DAPO-Math-17K" if g["pid"].startswith("dapo") else "MATH"
        F["g_rt"] = "[" + ", ".join(f"{x}." for x in g["r"]) + "]"
        F["g_k"], F["g_p"], F["g_mean"] = str(k), r(k / 8, 3), r(g["mean"], 3)
        F["g_std"] = r(g["std"], 3)
        ap = [x for x, y in zip(g["A"], g["r"]) if y == 1][0]
        an = [x for x, y in zip(g["A"], g["r"]) if y == 0][0]
        F["g_apos"], F["g_aneg"] = ("+" + r(ap, 2)), r(an, 2).replace("-", "&minus;")
        D["group"] = g
    if "8" in G:
        F["g8_k"] = "8"
        D["group8"] = G["8"]
    D["passes"] = {"dapo": C["passes_m_dapo"], "math": C["passes_m_math"]}
    D["examples"] = C["examples"]
    D["sample"] = C.get("opening")

# the sentences whose wording depends on the direction of a result, written by hand after reading the runs
S = load("sentences.json")
if S:
    F.update(S)
# every %%key%% the parts use gets a value: PENDING until its run exists (the sentences above wait for the runs)
for f in sorted(PARTS.glob("*.html")):
    for key in re.findall(r"%%([a-z0-9_]+)%%", f.read_text()):
        F.setdefault(key, "PENDING")
(PARTS / "22_js_rw_data.js").write_text("// written by src/data/make_page_js.py from src/data/out/*.json; do not edit by hand\nwindow.RWD="
                                        + json.dumps(D, ensure_ascii=False, separators=(",", ":")) + ";\n")
json.dump(F, open(OUT / "rw_facts.json", "w"), indent=1, ensure_ascii=False)
print("facts", len(F), "data keys", sorted(D))
