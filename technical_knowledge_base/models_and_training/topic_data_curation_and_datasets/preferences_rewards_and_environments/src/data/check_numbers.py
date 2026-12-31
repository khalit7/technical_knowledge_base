"""Checks the run numbers the Reading tab quotes against data/out/*.json and plain arithmetic (no browser):
every %%key%% filled, accuracies equal the sums of their verdict patterns, the filter counts follow from the
pass-rate histogram, the judge's counts add up to 200 pairs, and the group's advantages follow from its rewards
(TRL 1.20.0: std with n - 1, plus 1e-4). Exit status 1 on any problem."""
import json, os, pathlib, re, statistics, sys

HERE = pathlib.Path(__file__).resolve().parent
OUT = pathlib.Path(os.environ.get("RW_OUT") or HERE / "out")
PAGE = HERE.parents[1] / "index.html"
bad = []


def ok(c, msg):
    if not c:
        bad.append(msg)


html = PAGE.read_text()
left = sorted(set(re.findall(r"%%[a-z0-9_]+%%", html)))
ok(not left, f"unfilled: {left}")
ok("PENDING" not in html, f"PENDING left: {html.count('PENDING')}")
C = json.load(open(OUT / "check.json"))
J = json.load(open(OUT / "judge.json"))
F = json.load(open(OUT / "rw_facts.json"))
N = C["n_answers"]
ok(N == 200 * 8, f"n_answers {N}")
for src in ("all", "dapo", "math"):
    P, A = C["pat_" + src], C["acc_" + src]
    ok(sum(P.values()) == A["total"], f"patterns {src} sum")
    for i, k in enumerate("emn"):
        ok(sum(v for p, v in P.items() if p[i] == "1") == A[k], f"acc {src} {k}")
H = C["passes_m"]
ok(sum(H.values()) == 200, "histogram sum")
fl = C["filters"]
ok(fl["dapo_keep_0_lt_p_lt_1"] == 200 - H["0"] - H["8"], "dapo filter")
ok(fl["olmo3_keep_p_le_5of8"] == sum(H[str(k)] for k in range(6)), "olmo filter")
ok(fl["olmo3_removed"] == H["6"] + H["7"] + H["8"], "olmo removed")
for s in ("dapo", "math"):
    ok(sum(C["passes_m_" + s].values()) == 100, f"histogram {s}")
for tag, s in J.items():
    if not isinstance(s, dict) or "pairs" not in s:
        continue
    if tag.endswith("_fp32") or "pairs_dropped_tie" not in s:
        continue
    ok(s["pairs"] + s["pairs_dropped_no_verdict"] + s["pairs_dropped_tie"] == 200, f"judge {tag} pairs")
    ok(s["flip_first_both"] + s["flip_second_both"] == s["flipped"], f"judge {tag} flip split")
    ok(s["calls"] == 2 * s["pairs"], f"judge {tag} calls")
    ok(s["agree_both_orders"] + s["disagree_both_orders"] + s["flipped"] == s["pairs"], f"judge {tag} sum")
    ok(s["consistent"] == s["agree_both_orders"] + s["disagree_both_orders"], f"judge {tag} consistent")
    bl = s["by_length"]
    ok(bl["chosen_longer"]["pairs"] + bl["chosen_shorter"]["pairs"] <= 200, f"judge {tag} length split")
for src in ("math_int", "math_nonint"):
    x, P = C["norm_" + src], C["pat_" + src]
    ok(x["answers"] == C["acc_" + src]["total"] == sum(P.values()), f"norm {src} answers")
    ok(x["accepted_any"] == x["answers"] - P.get("000", 0), f"norm {src} accepted")
    ok(x["disagree"] == x["accepted_any"] - P.get("111", 0), f"norm {src} disagree")
    ok(x["accepted_em"] == sum(v for p, v in P.items() if p[0] == "1" or p[1] == "1"), f"norm {src} accepted em")
    ok(x["disagree_em"] == sum(v for p, v in P.items() if p[0] != p[1]), f"norm {src} disagree em")
ok(C["norm_math_int"]["prompts"] + C["norm_math_nonint"]["prompts"] == 100, "norm prompts")
for k, g in C["groups"].items():
    r = g["r"]
    m = sum(r) / len(r)
    sd = statistics.stdev(r)
    ok(abs(m - g["mean"]) < 1e-3 and abs(sd - g["std"]) < 1e-3, f"group {k} mean/std")
    for a, x in zip(g["A"], r):
        ok(abs(a - (x - m) / (sd + 1e-4)) < 1e-3, f"group {k} advantage")
    if k in ("0", "8"):
        ok(all(abs(a) < 1e-12 for a in g["A"]), f"group {k} not zero")
print(f"check_numbers: {len(bad)} problems")
for b in bad:
    print(" ", b)
sys.exit(1 if bad else 0)
