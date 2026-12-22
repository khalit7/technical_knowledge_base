"""Lesson 12's alert rules, tested: plays ten situations through rules.yml with promtool (Prometheus v3.6.0's own rule tester,
simulated time, no containers) and finds the minute at which each alert starts and stops. A fresh process every time; seconds.
  python l12_rules.py <promtool>        writes rules_test.yml (the incident's test, printed on the page) and ../runs/l12_rules.json
Load: 28 messages a second (1,680 a minute), healthy for 2 hours, then the situation, then healthy again."""
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PROMTOOL, N, H, END = sys.argv[1], 1680, 120, 240
inc = json.load(open(f"{HERE}/../runs/l12_incident.json"))["repeats"]
share = sorted(r["phases"]["broken"]["send"]["over_2s"] / r["phases"]["broken"]["send"]["n"] for r in inc)[1]
# name: (share of messages too slow or failed, minutes it lasts, are they errors)
CASES = {"incident": (round(share, 4), 120, False), "outage": (1.0, 30, True), "blip": (1.0, 0.5, True), "leak": (0.005, 120, False)}


def series(values):
    return " ".join(f"{v:.1f}" for v in values)


def test(share, minutes, errors):
    good, ok, err, g, o, e = [], [], [], 0, 0, 0
    for m in range(H + END + 1):
        good.append(g), ok.append(o), err.append(e)
        s = share * max(0, min(1, minutes - (m - H))) if m >= H else 0
        g += N * (1 - s)
        o += N * (1 - (s if errors else 0))
        e += N * (s if errors else 0)
    return [{"series": 'answer_start_seconds_bucket{route="send",status="200",le="2.0"}', "values": series(good)},
            {"series": 'answer_start_seconds_count{route="send",status="200"}', "values": series(ok)},
            {"series": 'answer_start_seconds_count{route="send",status="503"}', "values": series(err)},
            {"series": 'up{job="app"}', "values": f"1x{H + END}"}]


def firing(inputs, alert, rules=None):
    """Minutes after the start at which the alert fires: ask promtool to expect silence at every minute and read its complaints."""
    path = f"{HERE}/rules.yml"
    if rules:                          # a changed copy of the rules, to show what a part of them is for
        with tempfile.NamedTemporaryFile("w", suffix=".yml", delete=False) as f:
            f.write(rules)
        path = f.name
    doc = {"rule_files": [path], "evaluation_interval": "1m", "tests": [{"interval": "1m", "input_series": inputs,
           "alert_rule_test": [{"eval_time": f"{m}m", "alertname": alert, "exp_alerts": []} for m in range(H - 5, H + END)]}]}
    with tempfile.NamedTemporaryFile("w", suffix=".yml", delete=False) as f:
        json.dump(doc, f)
    out = subprocess.run([PROMTOOL, "test", "rules", f.name], capture_output=True, text=True)
    os.unlink(f.name)
    if rules:
        os.unlink(path)
    t = out.stdout + out.stderr
    mins = sorted({int(h or 0) * 60 + int(m or 0) - H for h, m in re.findall(r"time: (?:(\d+)h)?(?:(\d+)m)?", t)})
    return mins, t


res = {}
for name, (s, minutes, errors) in CASES.items():
    mins, _ = firing(test(s, minutes, errors), "MessagesBurnBudgetFast")
    res[name] = {"share": s, "minutes": minutes, "burn": round(s / .001, 1), "fires_at": mins[0] if mins else None, "last": mins[-1] if mins else None, "n": len(mins),
                 "budget_spent_when_paged": round(s / .001 * mins[0] / (30 * 24 * 60), 4) if mins else None, "budget_spent": round(s / .001 * minutes / (30 * 24 * 60), 4)}
gone = test(0, 0, False)
for x in gone:                       # the process dies: Prometheus gets no more samples, and up falls to 0
    v = x["values"].split(" ")
    x["values"] = " ".join(v[:H + 1]) + f" stale" if "up{" not in x["series"] else f"1x{H - 1} 0x{END}"
for a in ("MessagesBurnBudgetFast", "AppNotReporting"):
    mins, _ = firing(gone, a)
    res["gone_" + a] = {"fires_at": mins[0] if mins else None, "n": len(mins)}


def play(name, get, rules=None):
    mins, _ = firing(get, "MessagesBurnBudgetFast", rules)
    res[name] = {"fires_at": mins[0] if mins else None, "last": mins[-1] if mins else None, "n": len(mins)}


GOOD, COUNT = 'answer_start_seconds_bucket{route="send",status="200",le="2.0"}', 'answer_start_seconds_count{route="send",status="%s"}'
M, UP = range(H + END + 1), {"series": 'up{job="app"}', "values": f"1x{H + END}"}
# a release restarts the app at minute 0 and the new version answers every message with 500: no status="200" series exists any more
ends = " ".join([str(N * m) for m in range(H + 1)] + ["stale"])
bad = [{"series": GOOD, "values": ends}, {"series": COUNT % 200, "values": ends},
       {"series": COUNT % 500, "values": f"_x{H} " + " ".join(str(N * (m - H)) for m in M if m > H)}, UP]
play("bad_release", bad)
play("bad_release_without_vector0", bad, open(f"{HERE}/rules.yml").read().replace("or vector(0)", ""))
res["bad_release_AppNotReporting"] = {"n": len(firing(bad, "AppNotReporting")[0])}
assert res["bad_release_AppNotReporting"]["n"] == 0
# 3 in 100 messages are refused with 402, no credits left: the app works as it should
ok = series(N * m - .03 * N * max(0, m - H) for m in M)
no = [{"series": GOOD, "values": ok}, {"series": COUNT % 200, "values": ok}, {"series": COUNT % 402, "values": series(.03 * N * max(0, m - H) for m in M)}, UP]
play("refused", no)
play("refused_counted_as_failures", no, open(f"{HERE}/rules.yml").read().replace(', status!~"4.."', ""))
# every message hangs from minute 0 on: a message is counted when its handler returns, so every counter stands still while up is 1
still = series(N * min(m, H) for m in M)
play("hang", [{"series": GOOD, "values": still}, {"series": COUNT % 200, "values": still}, UP])
res["hang_AppNotReporting"] = {"n": len(firing([UP], "AppNotReporting")[0])}
# seven of eight copies are dead: does the second rule notice?
ups = [{"series": 'up{job="app",instance="%d"}' % k, "values": f"1x{H + END}" if k == 0 else f"1x{H - 1} 0x{END}"} for k in range(8)]
res["seven_of_eight_dead_AppNotReporting"] = {"n": len(firing(ups, "AppNotReporting")[0])}
# nobody writes for hours: every counter stands still, so the share is 0 / 0, and nothing fires
still = series(N * min(m, H) for m in M)
play("no_traffic", [{"series": GOOD, "values": still}, {"series": COUNT % 200, "values": still}, UP])
# a quiet night: one message every 6 minutes, and one of them, at minute 30, is too slow
few = [m // 6 for m in M]
play("quiet_night", [{"series": GOOD, "values": series(v - (m >= H + 30) for m, v in zip(M, few))}, {"series": COUNT % 200, "values": series(few)}, UP])
json.dump({"name": "rules", "promtool": subprocess.run([PROMTOOL, "--version"], capture_output=True, text=True).stdout.split("\n")[0].split(" (")[0],
           "setup": {"messages_a_minute": N, "healthy_before_min": H}, "cases": res}, open(f"{HERE}/../runs/l12_rules.json", "w"), indent=1)
print(json.dumps(res, indent=1))
