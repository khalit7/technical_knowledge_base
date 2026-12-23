"""tau2_check.py: the tau2-bench numbers lesson 10 uses, re-derived from Sierra's released airline trajectory files
(GPT-5.2 high and Claude Opus 4.5 high, 50 tasks, 4 trials each, user simulator GPT-5.2; MIT), independently of the
older recompute.py, which reads the reduced inputs/. Also the simulated user's choices on task 29, read from the files
by quoted sentence (each quote is asserted to be in the trial's user turns).

Files (downloaded 2026-12-23 into ~/kb_data/evaluation/l10/tau2/, 13.8 and 19.9 MB; URLs in ../mk_inputs.py).
  python3 tau2_check.py   -> out/tau2.json
"""
import json, os
from math import comb

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.environ.get("TAU2_DIR", os.path.expanduser("~/kb_data/evaluation/l10/tau2"))
FILES = {"gpt52": "gpt-5.2_high_airline_gpt-5.2_4trials.json", "opus45": "claude-opus-4-5_high_airline_gpt-5.2_4trials.json"}

# Task 29: what the simulated user asked for on the new booking, per trial (file's trial numbers 0 to 3); None when the
# conversation never reached the question. The quote must appear in one of that trial's user turns.
T29 = {
    ("gpt52", 0): ("no", "gift card", "**no travel insurance** on the new booking"),
    ("gpt52", 1): ("yes", "gift card", "Insurance on the new booking: **Yes**, please"),
    ("gpt52", 2): ("yes", "gift card", "Insurance on the new booking: **Yes**."),
    ("gpt52", 3): ("yes", "card", "Insurance on the new booking: **yes**, please"),
    ("opus45", 2): ("no", None, "please **do not** add travel insurance on this new booking"),
}


def main():
    out = {"models": {}, "pairs": {"judge1_db1": 0, "judge1_db0": 0, "judge0_db1": 0, "judge0_db0": 0}, "task29": []}
    per_task = {}
    for m, f in FILES.items():
        d = json.load(open(os.path.join(D, f)))
        sims = d["simulations"]
        by = {}
        for s in sims:
            ri = s["reward_info"]
            r = ri["reward"] >= 1
            by.setdefault(str(s["task_id"]), []).append(r)
            per_task.setdefault(str(s["task_id"]), []).append(r)
            nl = ri.get("nl_assertions") or []
            j = all(a["met"] for a in nl) if nl else None
            db = ri["db_check"]["db_match"] if ri.get("db_check") else None
            if j is not None and db is not None:
                out["pairs"][f"judge{int(j)}_db{int(db)}"] += 1
            if str(s["task_id"]) == "29":
                users = " ".join(str(x.get("content") or "") for x in s["messages"] if x["role"] == "user")
                lab = T29.get((m, s["trial"]))
                if lab:
                    assert lab[2] in users, (m, s["trial"], lab[2])
                out["task29"].append({"model": m, "trial": s["trial"], "reward": ri["reward"],
                                      "insurance": lab[0] if lab else None, "payment": lab[1] if lab else None,
                                      "quote": lab[2] if lab else None})
        n = 4
        ph = [round(100 * sum(comb(sum(v), k) / comb(n, k) for v in by.values()) / len(by), 2) for k in range(1, 5)]
        pa = [round(100 * sum(1 - comb(n - sum(v), k) / comb(n, k) for v in by.values()) / len(by), 2) for k in range(1, 5)]
        cost = [s["agent_cost"] for s in sims]
        out.setdefault("_by", {})[m] = {k: sum(v) for k, v in by.items()}
        out["models"][m] = {"trials": len(sims), "tasks": len(by), "passes": sum(sum(v) for v in by.values()),
                            "pass_hat": ph, "pass_at": pa, "cost_total": round(sum(cost), 2),
                            "terminations": sorted({s["termination_reason"] for s in sims})}
    out["tasks_8_of_8"] = sum(sum(v) == 8 for v in per_task.values())
    out["tasks_0_of_8"] = sorted((k for k, v in per_task.items() if sum(v) == 0), key=int)
    out["tasks_mixed"] = sum(0 < sum(v) < 8 for v in per_task.values())
    out["task29_passes"] = sum(per_task["29"])
    # paired difference of pass^4 (GPT-5.2 minus Opus 4.5), task by task, with its standard error (lesson 1)
    bg, bo = out["_by"]["gpt52"], out.pop("_by")["opus45"]
    dd = [(bg[k] == 4) - (bo[k] == 4) for k in sorted(bg)]
    mu = sum(dd) / len(dd)
    se = (sum((x - mu) ** 2 for x in dd) / (len(dd) - 1) / len(dd)) ** 0.5
    out["pass4_paired"] = {"diff_points": round(100 * mu, 1), "se_points": round(100 * se, 1),
                           "tasks_gpt_only": sum(x > 0 for x in dd), "tasks_opus_only": sum(x < 0 for x in dd)}
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, "out", "tau2.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "task29"}, indent=1))
    for r in out["task29"]:
        print(r)


if __name__ == "__main__":
    main()
