"""Lesson 3's numbers for the page: reads src/runs/l3_*.json (this lesson's runs) and writes
out/l3.json ({"tokens": {NAME: text}}, filled into @NAME@ by build.sh) and parts/23_js_l3_data.js (window.L3, for the figures).
Every number on the Reading tab comes from here. Run by build.sh; prints the tokens with --print."""
import json
import re
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
R = HERE / "runs"
J = lambda n: json.loads((R / f"{n}.json").read_text())
med = st.median
f1 = lambda x: f"{x:.1f}"
f2 = lambda x: f"{x:.2f}"
T = {}

# ---- unit tests (the world's 14)
u = J("l3_unit")
secs = [float(re.search(r"in ([\d.]+)s", r["summary"]).group(1)) for r in u["repeats"]]
T["U_N"] = str(re.search(r"(\d+) passed", u["repeats"][0]["summary"]).group(1))
T["U_S"] = f2(med(secs))
T["U_WALL"] = f2(med(r["wall_s"] for r in u["repeats"]))

# ---- the spend race: fakes and Postgres (test_spend.py, three repeats) and its catch rate (race_rate.py, 200 runs)
sp = J("l3_spend")
def outcome(name):
    msgs = [r["tests"][name]["message"] for r in sp["repeats"]]
    outs = [r["tests"][name]["outcome"] for r in sp["repeats"]]
    return outs, msgs
for key, name in [("SP_FAKE_RW", "test_fake_store_charges_exactly_ten[read_then_write]"),
                  ("SP_PAUSE_RW", "test_pausing_fake_charges_exactly_ten[read_then_write]"),
                  ("SP_PG_RW", "test_postgres_charges_exactly_ten[read_then_write]"),
                  ("SP_PG_ONE", "test_postgres_charges_exactly_ten[one_statement]")]:
    outs, msgs = outcome(name)
    T[key + "_OUT"] = outs[0] if len(set(outs)) == 1 else "/".join(outs)
pause = [tuple(map(int, re.search(r"\((\d+), (\d+)\)", m).groups())) for m in outcome("test_pausing_fake_charges_exactly_ten[read_then_write]")[1]]
assert len(set(pause)) == 1
T["SP_PAUSE_CHARGED"], T["SP_PAUSE_FINAL"] = map(str, pause[0])
pg3 = [tuple(map(int, re.search(r"\((\d+), (\d+)\)", m).groups())) for m in outcome("test_postgres_charges_exactly_ten[read_then_write]")[1]]
T["SP_PG3"] = ", ".join(f"{c} charged, balance {b}" for c, b in pg3)
T["SP_PG_TEST_S"] = f2(med(float(r["tests"]["test_postgres_charges_exactly_ten[read_then_write]"]["props"]["race_s"]) for r in sp["repeats"]))   # the race alone
rr = J("l3_race_rate")["results"]
reps = [rr] + [J(f"l3_race_rate_r{i}")["results"] for i in (2, 3, 4)]   # four containers, 200 runs each
p = rr["postgres.read_then_write"]
T["RR_RUNS"] = str(p["runs"]); T["RR_CONTAINERS"] = str(len(reps)); T["RR_ALL_RUNS"] = f'{p["runs"] * len(reps):,}'
for k in ("postgres.one_statement", "fake.read_then_write", "fake_pause.read_then_write", "fake.one_statement", "fake_pause.one_statement"):
    assert len({json.dumps({x: r[k][x] for x in ("caught", "charged")}) for r in reps}) == 1, k   # the same on every container
pr = [r["postgres.read_then_write"] for r in reps]
assert all(x["caught"] == x["runs"] for x in pr)
T["RR_CAUGHT"] = f'{sum(x["caught"] for x in pr):,}'; T["RR_RUNS_PG"] = T["RR_ALL_RUNS"]
ch = sorted({c for x in pr for c in x["charged"]})
T["RR_CHARGED"] = f"{ch[0]} to {ch[-1]}"
cnt = {}
for x in pr[1:]:
    for c, n in x["charged_counts"].items(): cnt[c] = cnt.get(c, 0) + n
top = max(cnt, key=cnt.get)
T["RR_CHARGED_TOP"] = top; T["RR_CHARGED_TOP_N"] = str(cnt[top]); T["RR_COUNTED"] = str(sum(cnt.values()))
T["RR_CHARGED_MED"] = str(p["charged_median"])
fb = sorted({b for x in pr for b in x["final_balances"]})
T["RR_FINAL_MIN"], T["RR_FINAL_MAX"] = str(fb[0]), str(fb[-1])
T["RR_FINAL_MED"] = str(sorted(x["final_balance_median"] for x in pr)[len(pr) // 2])
T["RR_ONE_CAUGHT"] = str(rr["postgres.one_statement"]["caught"])
T["RR_FAKE_CAUGHT"] = str(rr["fake.read_then_write"]["caught"])
T["RR_PAUSE_CAUGHT"] = str(rr["fake_pause.read_then_write"]["caught"])
T["RR_PAUSE_CHARGED"] = " or ".join(map(str, rr["fake_pause.read_then_write"]["charged"]))
T["RR_PAUSE_FINAL"] = str(rr["fake_pause.read_then_write"]["final_balance_median"])
assert rr["fake.read_then_write"]["charged"] == [10] and rr["fake.read_then_write"]["final_balances"] == [0]

# ---- the app's own integration tests on a fresh container (and coverage of the 24 tests)
ig = J("l3_integ")
starts = [r["container_start_s"] for r in ig["repeats"]] + [r["times"]["container_start_s"] for r in sp["repeats"]]
T["PG_START"] = f1(med(starts))
T["IG_SEED"] = f1(med(r["seed_s"] for r in ig["repeats"]))
T["IG_TESTS"] = f1(med(float(re.search(r"in ([\d.]+)s", r["summary"]).group(1)) for r in ig["repeats"]))
cv = ig["coverage"]["totals"]
T["COV_STMT"] = str(round(cv["percent_statements_covered"])); T["COV_STMT_N"] = str(cv["covered_lines"]); T["COV_STMT_ALL"] = str(cv["num_statements"])
T["COV_BR"] = str(round(cv["percent_branches_covered"])); T["COV_BR_N"] = str(cv["covered_branches"]); T["COV_BR_ALL"] = str(cv["num_branches"]); T["COV_BR_PART"] = str(cv["num_partial_branches"])
T["COV_ALL"] = str(round(cv["percent_covered"]))
a = ig["coverage"]["files"]["auth.py"]
T["COV_AUTH"] = str(round(a["percent_covered"])); T["COV_AUTH_N"] = str(a["num_statements"]); T["COV_AUTH_BR"] = str(a["num_branches"])
files = {k: round(v["percent_statements_covered"]) for k, v in ig["coverage"]["files"].items()}
T["COV_MAIN"] = str(files["main.py"]); T["COV_CACHE"] = str(files["cache.py"])

# ---- property-based testing: the sweep (50 seeds x budgets x strategies) and the fixed parser
ps = J("l3_prop_sweep")["summary"]; pf = J("l3_prop_sweep_fixed")["summary"]
for k, v in ps.items():
    K = k.upper()
    T[f"PS_{K}_FOUND"] = str(v["found"]); T[f"PS_{K}_RUNS"] = str(v["runs"]); T[f"PS_{K}_AT"] = str(v["first_failure_median"])
    T[f"PS_{K}_FIXED"] = str(pf[k]["found"])
s0 = [x for x in J("l3_prop_sweep")["runs"] if x["seed"] == 0 and x["budget"] == 100 and x["strategy"] == "text"][0]
_pf = J("l3_prop_sweep_fixed")["summary"]
T["PS_FIX_100_S"] = f'{_pf["text_100"]["seconds_median"]:.2f}'; T["PS_FIX_1000_S"] = f'{_pf["text_1000"]["seconds_median"]:.1f}'
T["PS_S0_AT"] = str(s0["first_failure_at_input"]); T["PS_S0_TOTAL"] = str(s0["inputs_total"])
T["PS_TE_1000"] = str(ps["text_1000"]["errors"].get("TypeError", 0)); T["PS_VE_1000"] = str(ps["text_1000"]["errors"].get("ValueError", 0))

# ---- fault injection: the model call, in-process (test_model_call.py, three repeats)
m = J("l3_model")
def prop(name, k): return [r["tests"][name]["props"][k] for r in m["repeats"]]
def took(name): return med(float(x) for x in prop(name, "took_s"))        # the request alone (recorded by the test)
FI = {"OK": "test_a_reply_costs_one_credit_and_is_stored", "ERR": "test_model_error_answers_503_and_refunds",
      "DL": "test_model_hang_is_cut_off_by_the_deadline_and_refunds",
      "HANG": "test_model_hang_without_a_deadline_still_answers_within_a_second", "CUT": "test_a_cut_reply_is_refunded_or_stored"}
for k, name in FI.items():
    T[f"FI_{k}_S"] = f"{took(name):.3f}" if k != "HANG" else f1(took(name))
    st_, bal = set(prop(name, "status")), set(prop(name, "balance"))
    assert len(st_) == 1 and len(bal) == 1, (k, st_, bal)                 # the same outcome in every repeat
    T[f"FI_{k}_STATUS"], T[f"FI_{k}_BAL"] = st_.pop(), bal.pop()
# what the page's fault table says, checked against the recorded outcomes
assert (T["FI_OK_STATUS"], T["FI_OK_BAL"]) == ("200", "99") and (T["FI_ERR_STATUS"], T["FI_ERR_BAL"]) == ("503", "100")
assert (T["FI_DL_STATUS"], T["FI_DL_BAL"]) == ("503", "100") and (T["FI_HANG_STATUS"], T["FI_HANG_BAL"]) == ("200", "99")
assert (T["FI_CUT_STATUS"], T["FI_CUT_BAL"]) == ("503", "100")
assert set(prop(FI["HANG"], "reply_chars")) == {"0"}   # the stub ends a hang without a token: an empty reply
assert set(prop(FI["HANG"], "stored")) == {"True"} and set(prop(FI["CUT"], "stored")) == {"False"}

# ---- end to end: the core stack over HTTP (test_e2e.py, three repeats)
e = J("l3_e2e")
T["E2E_UP"] = f1(med(r["stack_up_s"] for r in e["repeats"])); T["E2E_DOWN"] = f1(med(r["stack_down_s"] for r in e["repeats"]))
T["E2E_S"] = f2(med(float(re.search(r"in ([\d.]+)s", r["summary"]).group(1)) for r in e["repeats"]))
T["E2E_HAPPY_S"] = f2(med(r["tests"]["test_a_new_user_sends_a_message_and_reads_the_reply"]["seconds"] for r in e["repeats"]))
cut = e["repeats"][0]["tests"]["test_a_reply_cut_mid_stream_is_refunded_or_stored"]["message"]
assert all(r["tests"]["test_a_reply_cut_mid_stream_is_refunded_or_stored"]["message"] == cut for r in e["repeats"])
T["E2E_CUT_TOK"] = re.search(r"got (\d+) tokens", cut).group(1)
tok = [r["tests"]["test_a_strange_token_is_refused_not_a_crash"]["message"] for r in e["repeats"]]
T["E2E_TOKEN_STATUS"] = re.search(r"assert (\d+) == 401", tok[0]).group(1)

# ---- flaky tests
fl = J("l3_flaky")
b = [int(x.split()[0]) for x in fl["random_batches"]]
T["FL_BATCHES"] = ", ".join(map(str, b)); T["FL_FAILS"] = f"{sum(b):,}"; T["FL_RUNS"] = f"{2000 * len(b):,}"
T["FL_PCT"] = f"{100 * sum(b) / (2000 * len(b)):.1f}"; T["FL_MIN"] = str(min(b)); T["FL_MAX"] = str(max(b))
T["FL_FIXED"] = re.search(r"(\d+) passed", fl["fixed_random"]).group(1); T["FL_FIXED"] = f"{int(T['FL_FIXED']):,}"
T["FL_ORD"] = str(fl["orders"]["test_flaky_order.py"]["failed"]); T["FL_ORD_N"] = str(fl["orders"]["test_flaky_order.py"]["orders"])
T["FL_ORD_FIX"] = str(fl["orders"]["test_fixed_order.py"]["failed"])

# ---- mutation recheck
mu = J("l3_mutation_recheck")
T["MU_N"] = str(mu["mutants"]); T["MU_WEAK"] = str(mu["weak_kills"]); T["MU_STRONG"] = str(mu["strong_kills"])
T["MU_SURV"] = str(mu["mutants"] - mu["weak_kills"])

# ---- CI, run locally
ci = {}
for v in ["base", "spend_change", "auth_revert"]:
    d = J(f"l3_ci_{v}")
    jobs = {}
    for j in d["jobs"]:
        steps = j.get("steps") or []
        jobs[j["job"]] = {"result": "skipped" if not steps else ("failure" if any(s["exit"] for s in steps) else "success"),
                          "seconds": round(sum(s["seconds"] for s in steps), 1),
                          "steps": [{"name": s["name"], "s": s["seconds"], "exit": s["exit"]} for s in steps],
                          "healthy_s": (j.get("services") or {}).get("postgres", {}).get("healthy_after_s")}
    ci[v] = {"jobs": jobs, "seconds": round(d["seconds"], 1)}
    V = v.upper()
    T[f"CI_{V}_S"] = f"{round(d['seconds'])}"
    for jn, jd in jobs.items():
        T[f"CI_{V}_{jn.upper()}"] = jd["result"]; T[f"CI_{V}_{jn.upper()}_S"] = f1(jd["seconds"])
inst = [s["s"] for v in ci.values() for j in v["jobs"].values() for s in j["steps"] if s["name"].startswith("Install")]
T["CI_BASE_INTEGRATION_HEALTHY"] = f1(ci["base"]["jobs"]["integration"]["healthy_s"])
T["CI_INSTALL"] = f"{round(med(inst))}"
ut = [s["s"] for v in ci.values() for s in v["jobs"]["unit"]["steps"] if s["name"].startswith("Unit")]
T["CI_UNIT_TESTS_S"] = f1(med(ut))

# ---- machine
mc = u["machine"]; T["MACHINE"] = mc["cpu"]; T["RUN_DATE"] = u["date"]
vers = u["versions"]
for k in ["pytest", "hypothesis", "testcontainers", "mutmut", "coverage", "httpx"]:
    T["V_" + k.upper()] = vers[k]

out = HERE / "out"; out.mkdir(exist_ok=True)
T["LV_INT_ALL"] = f'{float(T["PG_START"]) + float(T["IG_SEED"]) + float(T["IG_TESTS"]):.1f}'; T["LV_E2E_ALL"] = f'{float(T["E2E_UP"]) + float(T["E2E_S"]):.1f}'
(out / "l3.json").write_text(json.dumps({"tokens": T}, indent=1, ensure_ascii=True) + "\n")
data = {"tokens": T, "ci": ci, "flaky": b, "race": {k: {"runs": sum(r[k]["runs"] for r in reps), "caught": sum(r[k]["caught"] for r in reps), "charged": sorted({c for r in reps for c in r[k]["charged"]}), "final_balance_median": v["final_balance_median"]} for k, v in rr.items()},
        "prop": {k: {"found": v["found"], "runs": v["runs"], "at": v["first_failure_median"]} for k, v in ps.items()},
        "prop_fixed": {k: pf[k]["found"] for k in pf}, "s0": {"total": s0["inputs_total"], "fails": s0["failing_inputs"]},
        "fault": {"err": float(T["FI_ERR_S"]), "dl": float(T["FI_DL_S"]), "hang": float(T["FI_HANG_S"]), "cut": float(T["FI_CUT_S"]), "ok": float(T["FI_OK_S"])},
        "levels": {"unit": {"n": int(T["U_N"]), "setup": 0, "run": float(T["U_S"])},
                   "integ": {"n": 10, "setup": float(T["PG_START"]) + float(T["IG_SEED"]), "run": float(T["IG_TESTS"])},
                   "e2e": {"n": 3, "setup": float(T["E2E_UP"]), "run": float(T["E2E_S"])}}}
(HERE / "parts" / "23_js_l3_data.js").write_text(
    "// ---- Lesson 3's measured numbers (written by src/code/l3_page.py from src/runs/l3_*.json; do not edit) ----\n"
    "window.L3=" + json.dumps(data, ensure_ascii=True) + ";\n")
if "--print" in sys.argv:
    for k, v in T.items():
        print(k, "=", v)
