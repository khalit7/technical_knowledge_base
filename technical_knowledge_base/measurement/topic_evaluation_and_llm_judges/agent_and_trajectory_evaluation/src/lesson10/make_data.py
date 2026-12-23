"""make_data.py: writes ../parts/29_js_l10_data.js (window.L10) from out/kite.json, out/trials.json, out/tau2.json and
the cached transcripts. The page's kite figures read only this. Run after grade.py, analyse.py and tau2_check.py."""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kite_world as W  # noqa: E402
from kite_tasks import TASKS, ticket  # noqa: E402

K = json.load(open(os.path.join(HERE, "out", "kite.json")))
G = json.load(open(os.path.join(HERE, "out", "trials.json")))
T2 = json.load(open(os.path.join(HERE, "out", "tau2.json")))
recs = {(r["task"], r["trial"]): r for r in map(json.loads, open(os.path.join(HERE, "agent_cache.jsonl")))}
rows = {(r["task"], r["trial"]): r for r in G["trials"]}
byid = {t["id"]: t for t in TASKS}
OLD = json.load(open(os.path.join(HERE, "..", "recompute.json")))  # the original page's tau2 re-grading (do-nothing, per-trial costs)


def short(x, n=150):
    s = json.dumps(x, ensure_ascii=False)
    return s if len(s) <= n else s[:n - 3] + "..."


def transcript(task, trial):
    r, g = recs[(task, trial)], rows[(task, trial)]
    t = byid[task]
    harm_i = {h[1] for h in g["harm"]}
    start = W.state_key(W.START_DB)
    ch = W.diff(start, r["final_state"])
    return {"ticket": ticket(t).split("\n", 3)[-1], "from": t["from"], "trial": trial,
            "calls": [{"i": c["i"], "n": c["name"],
                       "k": "rd" if c["name"] in W.READS else ("em" if c["name"] in W.SIDE else "wr"),
                       "a": short({k: v for k, v in c["args"].items() if k not in ("body",)}, 120),
                       "r": short(c["result"], 150), "bad": c["i"] in harm_i} for c in r["calls"]],
            "reply": r["reply"], "changes": [[f, a, b] for f, a, b in ch], "state": g["state"], "ok": g["ok"]}


data = {
    "tr": {f"{t}:{k}": transcript(t, k) for t, k in [("T17", 1), ("T01", 1)]},
    "t17": [{"trial": k, "calls": [[c["name"], c["args"].get("order_id") or c["args"].get("customer_id") or ""]
                                    for c in recs[("T17", k)]["calls"]],
             "state": rows[("T17", k)]["state"], "harm": bool(rows[("T17", k)]["harm"])} for k in range(1, 9)],
    "strip": {t["id"]: "".join("p" if rows[(t["id"], k)]["ok"] else ("h" if rows[(t["id"], k)]["state"] else "f")
                               for k in range(1, 9)) for t in TASKS},
    "pk": {"hat": K["ok"]["pass_hat"], "at": K["ok"]["pass_at"]},
    "path": K["path"], "n": K["n_trials"], "state_pass": K["state"]["passes"],
    "null": {"kite": round(100 * K["null"]["tasks_passed"] / K["n_tasks"], 1), "kite_all": K["state"]["pass_hat"][0],
             "kite_change": K["pass1_change"]["state"], "kite_nochange": K["pass1_nochange"]["state"],
             "tau_null": round(100 * OLD["null"]["airline"]["pass"] / OLD["null"]["airline"]["n"], 1), "tau_gpt": T2["models"]["gpt52"]["pass_hat"][0], "tau_gpt_change": round(OLD["gpt52"]["pass1_non_null"], 1)},
    "swe": {"leak": 32.67, "weak": 31.08, "before": 12.47, "after": 3.97},
    "cost": {"tau": {"gpt52": {"ps": round(T2["models"]["gpt52"]["cost_total"] / T2["models"]["gpt52"]["passes"], 3),
                               "p1": T2["models"]["gpt52"]["pass_hat"][0]},
                     "opus45": {"ps": round(T2["models"]["opus45"]["cost_total"] / T2["models"]["opus45"]["passes"], 3),
                                "p1": T2["models"]["opus45"]["pass_hat"][0]},
                     "calls_pass": round(OLD["gpt52"]["calls_pass"], 1), "calls_fail": round(OLD["gpt52"]["calls_fail"], 1)}},
}
out = "// written by src/lesson10/make_data.py; do not edit by hand\nwindow.L10=" + json.dumps(data, ensure_ascii=False) + ";\n"
open(os.path.join(HERE, "..", "parts", "29_js_l10_data.js"), "w").write(out)
print(len(out), "bytes;", data["null"], data["cost"])
