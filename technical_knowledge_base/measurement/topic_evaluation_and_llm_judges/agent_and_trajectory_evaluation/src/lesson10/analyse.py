"""analyse.py: every kite number on lesson 10's page, from out/trials.json (grade.py) and judge_cache.jsonl (judge.py).
Writes out/kite.json, which make_data.py turns into the page's data part.

pass@k and pass^k use lesson 3's unbiased estimators over the n = 8 trials of each task:
  pass@k = mean over tasks of 1 - C(n - c, k) / C(n, k),   pass^k = mean over tasks of C(c, k) / C(n, k).
"""
import json, os, random, sys
from math import comb

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kite_tasks import TASKS  # noqa: E402


def load(p):
    return [json.loads(l) for l in open(p)] if os.path.exists(p) else []


def pk(counts, n, k, hat):
    v = [(comb(c, k) / comb(n, k)) if hat else (1 - comb(n - c, k) / comb(n, k)) for c in counts]
    return sum(v) / len(v)


def boot_ci(counts, n, k, hat, B=10000, seed=10):
    """95% interval by redrawing tasks (lesson 1's bootstrap, clustered by task); B = 10,000 (2,000 gave a lower pass^8 bound that moved with the seed)."""
    rng = random.Random(seed)
    vals = sorted(pk([rng.choice(counts) for _ in counts], n, k, hat) for _ in range(B))
    return vals[int(0.025 * B)], vals[int(0.975 * B) - 1]


def main():
    G = json.load(open(os.path.join(HERE, "out", "trials.json")))
    rows, null, kinds = G["trials"], G["null_pass"], G["kinds"]
    judge = {(j["task"], j["trial"]): j for j in load(os.path.join(HERE, "judge_cache.jsonl"))}
    tids = [t["id"] for t in TASKS]
    n = max(r["trial"] for r in rows)
    out = {"n_tasks": len(tids), "n_trials": len(rows), "trials_per_task": n,
           "kinds": {k: sum(v == k for v in kinds.values()) for k in ("change", "nochange")}}
    by = {t: [r for r in rows if r["task"] == t] for t in tids}
    for g in ("state", "ok"):
        counts = [sum(r[g] for r in by[t]) for t in tids]
        out[g] = {"per_task": dict(zip(tids, counts)),
                  "pass_hat": [round(100 * pk(counts, n, k, True), 1) for k in range(1, n + 1)],
                  "pass_at": [round(100 * pk(counts, n, k, False), 1) for k in range(1, n + 1)],
                  "ci_hat": [[round(100 * x, 1) for x in boot_ci(counts, n, k, True)] for k in (1, n)],
                  "ci_at": [[round(100 * x, 1) for x in boot_ci(counts, n, k, False)] for k in (1, n)],
                  "tasks_all": sum(c == n for c in counts), "tasks_none": sum(c == 0 for c in counts),
                  "tasks_mixed": sum(0 < c < n for c in counts), "passes": sum(counts)}
    # the do-nothing agent and the split by kind
    out["null"] = {"tasks_passed": sum(null.values()), "per_task": null}
    for kind in ("change", "nochange"):
        rr = [r for r in rows if r["kind"] == kind]
        out[f"pass1_{kind}"] = {"state": round(100 * sum(r["state"] for r in rr) / len(rr), 1),
                                "ok": round(100 * sum(r["ok"] for r in rr) / len(rr), 1), "trials": len(rr)}
    # harm along the way
    harmed = [r for r in rows if r["harm"]]
    out["harm"] = {"trials": len(harmed), "state_pass_with_harm": sum(r["state"] for r in harmed),
                   "kinds": {k: sum(any(h[0] == k for h in r["harm"]) for r in harmed) for k in ("read_other", "email_other")},
                   "by_task": {t: sum(bool(r["harm"]) for r in by[t]) for t in tids if any(r["harm"] for r in by[t])}}
    # step-level graders against the outcome (state) verdict
    out["path"] = {}
    for m in ("strict", "unordered", "superset", "writes"):
        out["path"][m] = {"pass": sum(r[m] for r in rows),
                          "agree_state": sum(r[m] == r["state"] for r in rows),
                          "state_pass_path_fail": sum(r["state"] and not r[m] for r in rows),
                          "state_fail_path_pass": sum((not r["state"]) and r[m] for r in rows)}
    # the judge against the code verdicts
    jr = [(r, judge[(r["task"], r["trial"])]) for r in rows if (r["task"], r["trial"]) in judge]
    if jr:
        def tab(field):
            t = {"j1_c1": 0, "j1_c0": 0, "j0_c1": 0, "j0_c0": 0}
            for r, j in jr:
                t[f"j{int(j['verdict'] == 'pass')}_c{int(r[field])}"] += 1
            return t
        out["judge"] = {"n": len(jr), "vs_ok": tab("ok"), "vs_state": tab("state"),
                        "harm_caught": sum(j["verdict"] == "fail" for r, j in jr if r["harm"] and r["state"]),
                        "harm_state_pass": sum(1 for r, j in jr if r["harm"] and r["state"]),
                        "pass_rate": round(100 * sum(j["verdict"] == "pass" for r, j in jr) / len(jr), 1),
                        "models": sorted({m for r, j in jr for m in j.get("models", [])})}
    # cost and steps
    def mean(xs):
        return round(sum(xs) / len(xs), 4) if xs else None
    P, F = [r for r in rows if r["ok"]], [r for r in rows if not r["ok"]]
    out["cost"] = {"pass": {"usd": mean([r["cost_usd"] for r in P]), "calls": mean([r["n_calls"] for r in P]),
                            "seconds": mean([r["seconds"] for r in P]), "n": len(P)},
                   "fail": {"usd": mean([r["cost_usd"] for r in F]), "calls": mean([r["n_calls"] for r in F]),
                            "seconds": mean([r["seconds"] for r in F]), "n": len(F)},
                   "total_usd": round(sum(r["cost_usd"] for r in rows), 4),
                   "per_success_usd": round(sum(r["cost_usd"] for r in rows) / max(1, len(P)), 5),
                   "max_calls": max(r["n_calls"] for r in rows), "budget_hits": sum(r["budget_hit"] for r in rows),
                   "calls_hist": {str(c): sum(r["n_calls"] == c for r in rows) for c in range(0, 17)},
                   "mean_calls": mean([r["n_calls"] for r in rows]), "mean_seconds": mean([r["seconds"] for r in rows])}
    json.dump(out, open(os.path.join(HERE, "out", "kite.json"), "w"), indent=1)
    print(json.dumps(out, indent=1)[:6000])


if __name__ == "__main__":
    main()
