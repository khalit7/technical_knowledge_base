"""Write the page's data (parts/22b_js_l12_data.js, window.L12) and the prose tokens (out/l12.json) from this page's runs.

Reads src/runs/l12_{incident,lines,page,cost,restart,series,rules}.json (made by l12_runs.py, l12_extract.py, l12_rules.py) and the printed
parts of l12_watch.py, l12_tracing.py and rules.yml. Every number a tab prints from a run is a token @NAME@ filled by build.sh. The
incident's page numbers come from one whole repeat, the middle one by the number of messages slower than 2 s; every repeat is in
Advanced A1. Words that state a number or a relation are asserted here, so a rerun that changes them stops the build."""
import html
import json
import os
import re
import statistics as st
from datetime import datetime, timezone

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..")
load = lambda n: json.load(open(os.path.join(SRC, "runs", f"l12_{n}.json")))
med, esc = st.median, lambda s: html.escape(s, quote=False)
n0, f1, f2 = (lambda x: f"{x + 1e-9:,.0f}"), (lambda x: f"{x + 1e-9:.1f}"), (lambda x: f"{x + 1e-9:.2f}")
T, D = {}, {}
sec = lambda ms: f2(ms / 1000)

inc, lines, cost = load("incident")["repeats"], load("lines")["repeats"], load("cost")["variants"]
CUTS = {"A": (0, 60), "B": (60, 180), "F": (190, 270)}
for x in lines:
    x["cut"] = {k: [ms for s, ms, _ in x["sends"] if a <= s < b] for k, (a, b) in CUTS.items()}
    assert x["not_200"] == 0
slow = lambda x: sum(v > 2000 for v in x["cut"]["B"])
K = sorted(range(3), key=lambda k: slow(lines[k]))[1]
r, x = inc[K], lines[K]
pct = lambda v, q: float(np.percentile(v, q))

# the opening and section 1
acc = [re.sub(r"\(address\):\d+", "(address)", a) for a in x["access"]]
assert all("200 OK" in a for a in acc)
T["ACCESS"] = "\n".join(esc(a) for a in acc)
inB = lambda s: 60 <= s < 180
T["INC_LINES"] = n0(round(sum(inB(s) for s, *_ in x["sends"]) + sum(inB(s) for s in x["read_s"]), -2))
T["INC_LINES"] = "about " + T["INC_LINES"]


def line(v, bold=()):
    s = esc(json.dumps(v))
    for b in bold:
        s = re.sub(rf'("{b}": (?:"[^"]*"|[\d.]+))', r"<b>\1</b>", s)
    return s


tn, ts = r["traces"]["normal"], r["traces"]["slow"]
for t in (tn, ts):
    t["log"].pop("s", None)
T["LOG_NORMAL"], T["LOG_SLOW"] = line(tn["log"]), line(ts["log"], ("answer_start_ms", "user", "request_id"))
T["LOG_NORMAL_MS"], T["SLOW_MS_S"] = f1(tn["log"]["answer_start_ms"]), f1(ts["log"]["answer_start_ms"] / 1000)
nB, sB = len(x["cut"]["B"]), slow(x)
T["SLOW_N"], T["SEND_N"], T["SLOW_PCT"] = n0(sB), n0(nB), f1(100 * sB / nB) + "%"
T["SLOW_USERS"] = n0(len({u for s, ms, u in x["sends"] if inB(s) and ms > 2000}))
T["SLOW_TENTH"] = n0(round(sB / 10))
T["MAX_S"] = f1(max(x["cut"]["B"]) / 1000)
bytes_ = med(q["log_bytes_per_line"]["p50"] for q in inc)
T["LOG_BYTES"], T["LOG_GB"] = n0(bytes_), n0(bytes_ * 50e6 / 1e9)
D["dots"] = [[round(s, 1), round(ms)] for s, ms, _ in x["sends"]]

# section 2
rs = load("restart")["repeats"]
dip = lambda q: min(v for t, v in q["rate"] if 70 <= t <= 115 and v is not None)
m = sorted(rs, key=dip)[1]
before = max(v for t, v in m["raw"] if t <= 72 and v is not None)
T["RS_BEFORE"], T["RS_DIP"] = n0(before), n0(dip(m))
assert dip(m) > 35, dip(m)
D["reset"] = {"raw": m["raw"], "rate": m["rate"]}
rate = [v for t, v in r["prom"]["rate"] if 90 <= t <= 175]
assert 25 < min(rate) and max(rate) < 32, (min(rate), max(rate))
src = open(f"{HERE}/l12_watch.py").read()
part = lambda s, k: re.search(rf"# page: {k}\n(.*?)\n *# end", s, re.S)[1]
T["CODE_METRICS"], T["CODE_WATCH"] = esc(part(src, "metrics")), esc(part(src, "watch"))
# section 2 prints only the lines it has taught; "..." marks what is left out (the whole function is in section 3's aside)
two = part(src, "metrics").split("ANSWER = ")[0].rstrip() + "\n\n" + part(src, "watch")
two = re.sub(r" +seconds = time.perf_counter\(\) - start\n", "", two).replace("    start = time.perf_counter()\n", "")
two = re.sub(r" +ANSWER\.labels.*", "        ...                                  # more lines: see section 3", two, flags=re.S)
T["CODE_SHORT"] = esc(two)
# the gauge, rebuilt from the log (l12_extract.py, waiting)
T["W_A"], T["W_B"], T["W_MAX"] = (n0(x["waiting"][k][m]) for k, m in (("A", "median"), ("B", "median"), ("B", "max")))
b1 = {k: v for k, v in r["estimate"]["buckets"]}
cum = [(k if k != float("inf") else None, v) for k, v in r["estimate"]["buckets"]]
pg_lines = load("page")["lines"]
val = lambda q: next(l for l in pg_lines if l.startswith(q)).split(" ")[1]
T["CNT"], T["GAUGE"] = val('requests_total{route="send",status="200"}'), val("requests_waiting")
assert float(T["CNT"]) < 10000
# this lesson's own time series on that page (the page's other lines are Python's and the rest of the app's)
own = sum(l.startswith(("requests_total", "requests_created", "requests_waiting", "answer_start_seconds_")) for l in pg_lines)
T["N_OWN"] = str(own)
T["CNT_N"] = n0(float(T["CNT"]))

# section 3
N = cum[-1][1]
D["bn"] = round(N)
D["buckets"] = [[0 if i == 0 else cum[i - 1][0], hi, round(v - (cum[i - 1][1] if i else 0))] for i, (hi, v) in enumerate(cum)]
shown = [c for c in cum if c[0] is None or c[0] >= .025]
lab = lambda h: "any time" if h is None else (f"{h:g} s" if h >= 1 else f"{h * 1000:g} ms")
assert all(v == 0 for h, v in cum if h is not None and h < .025)      # the two limits that the table leaves out
T["BTAB_H"] = "".join(f"<th>{lab(h)}</th>" for h, _ in shown)
T["BTAB_N"] = "".join(f'<td class="n">{n0(v)}</td>' for _, v in shown)
rank = .99 * N
i = next(i for i, (h, v) in enumerate(cum) if v >= rank)
lo, hi = cum[i - 1], cum[i]
est = lo[0] + (hi[0] - lo[0]) * (rank - lo[1]) / (hi[1] - lo[1])
assert abs(est * 1000 - r["estimate"]["prom_ms"]["0.99"]) < 5
ex = r["estimate"]["exact_ms"]
T.update(E_N=n0(N), E_RANK=f"{rank:,.2f}", E_LO=f"{lo[0]:g}", E_HI=f"{hi[0]:g}", E_LO_N=n0(lo[1]), E_HI_N=n0(hi[1]), E_P99=f2(est), X_P99=sec(ex["0.99"]))
T["E_WIDTH"], T["E_ABOVE"], T["E_IN"] = f"{hi[0] - lo[0]:g}", f"{rank - lo[1]:,.2f}", n0(hi[1] - lo[1])
assert f2(lo[0] + float(T["E_WIDTH"]) * float(T["E_ABOVE"]) / float(T["E_IN"].replace(",", ""))) == T["E_P99"]
D["exact"] = {str(k): v for k, v in ex.items()}
clean = lambda a: [[t, None if v is None else round(v, 4)] for t, v in a]
D["p50"], D["p99"] = clean(r["prom"]["p50"]), clean(r["prom"]["p99"])
A, B, F = x["cut"]["A"], x["cut"]["B"], x["cut"]["F"]
D["p99mid"] = med(v for t, v in D["p99"] if 90 <= t <= 150)
T.update(P50_B=n0(pct(B, 50)), P99_A=n0(pct(A, 99)), P99_B=f1(pct(B, 99) / 1000), MEAN_A=n0(np.mean(A)), MEAN_B=n0(np.mean(B)))
T["N_FAST"], T["N_FAST_A"] = [n0(100 * sum(v <= 250 for v in q) / len(q)) for q in (B, A)]
for k, v in (("A", A), ("B", B), ("F", F)):
    T[f"C_{k}_P50"], T[f"C_{k}_P99"], T[f"C_{k}_2S"] = n0(pct(v, 50)), n0(pct(v, 99)), f"{n0(sum(q > 2000 for q in v))} of {n0(len(v))}"
# the figure's caption: its p50 lies below the true rolling value nearly always, its p99 mostly above
roll = lambda at, q: pct([ms for s, ms, _ in x["sends"] if at - 30 <= s < at], q)
for k, q, sign in (("p50", 50, -1), ("p99", 99, 1)):
    pts = [(v * 1000 - roll(t, q)) * sign > 0 for t, v in D[k] if t >= 30 and v is not None]
    print(k, "on its usual side at", sum(pts), "of", len(pts))
    assert sum(pts) > .8 * len(pts), k
# opened chats, which touch no credits row, and the pool of 10 connections
read = {k: [ms for s, ms in zip(x["read_s"], x["read_ms"]) if a <= s < b] for k, (a, b) in CUTS.items()}
for k, v in read.items():
    T[f"R_{k}_P99"] = n0(pct(v, 99))
T["R_B_1S"] = n0(sum(v > 1000 for v in read["B"]))
assert all(y["pool"]["most_at_once"] == 10 for y in lines)
assert len(x["pool"]["all_waiting"]) == 1       # "once, for ..."
(p0, pd), = x["pool"]["all_waiting"]
stuck = [ms for s, ms in zip(x["read_s"], x["read_ms"]) if p0 <= s < p0 + pd]
T["POOL_S"], T["POOL_N"], T["POOL_MIN"] = f1(pd), n0(len(stuck)), n0(min(stuck) // 100 * 100)
print("chats opened while all 10 waited", len(stuck), min(stuck), med(stuck))
T["POOL_ALL"] = ", ".join(f1(sum(d for _, d in y["pool"]["all_waiting"])) for y in lines)
T["R_ALL"] = ", ".join(n0(pct([ms for s, ms in zip(y["read_s"], y["read_ms"]) if 60 <= s < 180], 99)) for y in lines)
print("pool", [y["pool"] for y in lines])
T["INC_ROWS"] = "".join(
    f'<tr><td>{k + 1}{" (shown in Reading)" if k == K else ""}</td>' + "".join(
        f'<td class="n">{n0(pct(y["cut"][c], 50))} / {n0(pct(y["cut"][c], 99))}</td><td class="n">{sum(q > 2000 for q in y["cut"][c])} of {n0(len(y["cut"][c]))}</td>' for c in "ABF")
    + f'<td class="n">{n0(inc[k]["estimate"]["prom_ms"]["0.99"])} / {n0(inc[k]["estimate"]["exact_ms"]["0.99"])}</td></tr>' for k, y in enumerate(lines))

# section 4
rows = load("series")["rows"]
size = lambda b: f"{b / 1e6:,.0f} MB" if b >= 1e7 else f"{b / 1e6:.1f} MB" if b >= 1e6 else f"{b / 1e3:,.0f} kB" if b >= 1e4 else f"{b / 1e3:.1f} kB"
tm = lambda v: f"{v / 1000:.1f} s" if v >= 1000 else f"{v:,.0f} ms" if v >= 10 else f"{v:.1f} ms"
for q in rows:
    assert q["series"] == 15 * q["users"], q
T["SERIES_ROWS"] = "\n".join(f'<tr><td class="n">{q["users"]:,}</td><td class="n">{q["series"]:,}</td><td class="n">{size(q["bytes"])}</td><td class="n">{tm(med(q["page_ms"]))}</td></tr>' for q in rows)
T["SER_S"] = f1(med(rows[-1]["page_ms"]) / 1000)
assert med(rows[-1]["page_ms"]) > 5000      # "longer than the 5 s"
D["ser"] = [{"users": q["users"], "bytes": q["bytes"], "label": size(q["bytes"])} for q in rows]

# section 5: the spans up to the first token
NAMES = [("BEGIN", "BEGIN"), ("COMMIT", "COMMIT"), ("ROLLBACK", "ROLLBACK"), ("pg_advisory_unlock_all", "RESET ALL (the pool)"), ("UPDATE credits", "UPDATE credits"),
         ("INSERT INTO messages", "INSERT INTO messages"), ("FROM conversations", "SELECT ... conversations"), ("UPDATE conversations", "UPDATE conversations"), ("FROM messages", "SELECT ... messages")]
ms = lambda us: us / 1000
lab_ms = lambda v: f"{n0(v)} ms" if v >= 100 else f"{v:.1f} ms" if v >= .05 else f"{v:.2f} ms"


def spans(t, mark=None):
    ft = min(ms(e["us"]) for s in t["spans"] for e in s["events"] if e["name"] == "first token")
    out = []
    for s in t["spans"]:
        if ms(s["start_us"]) > ft:
            continue
        sql = s["sql"] or ""
        g, nm = 1, "POST (whole request)"
        if s["service"] == "model":
            g, nm = 4, "the model server's own"
        elif s["name"] == "call the model":
            g, nm = 4, "call the model"
        elif sql or s["parent"]:
            nm = next((b for a, b in NAMES if a in sql), s["name"])
            g = 3 if "advisory" in sql else 2
        d = ms(s["us"])
        run_on = ms(s["start_us"]) + d > ft
        out.append({"n": nm, "g": g, "svc": s["service"], "a": round(ms(s["start_us"]), 3), "d": round(d, 3), "sql": int(bool(sql)),
                    "lab": "goes on" if run_on else lab_ms(d), "long": int(mark is not None and nm == mark)})
    return {"end": round(ft, 1), "spans": out}


D["tn"], D["ts"] = spans(tn), spans(ts, "UPDATE credits")
sp = lambda t, n: next(s["d"] for s in t["spans"] if s["n"] == n)
db = [s for s in D["tn"]["spans"] if s["g"] == 2]
print("db spans", [s["n"] for s in db], "|", [s["n"] for s in D["ts"]["spans"]])
assert len(db) == 6 and [s["n"] for s in D["ts"]["spans"]] == [s["n"] for s in D["tn"]["spans"]]
un, us = sp(D["tn"], "UPDATE credits"), sp(D["ts"], "UPDATE credits")
T.update(TN_ID=tn["trace_id"][:8] + "...", TS_ID=ts["trace_id"][:8] + "...", TS_ID_FULL=ts["trace_id"], TN_END=n0(D["tn"]["end"]), TS_END=n0(D["ts"]["end"]), TN_FT=f1(D["tn"]["end"]),
         TN_DB=f1(db[-1]["a"] + db[-1]["d"] - db[0]["a"]), TN_RST=f1(sp(D["tn"], "RESET ALL (the pool)")), TN_UPD=f1(un), TS_UPD=n0(us))
assert us / un > 3000
assert un < 1.5
T["RST_P50"] = f1(med(q["reset_ms"]["p50"] for q in inc))
tr = open(f"{HERE}/l12_tracing.py").read()
T["CODE_SETUP"], T["CODE_MODEL"] = esc(part(tr, "setup")), esc(part(tr, "model"))
two = re.search(r" +FastAPIInstrumentor\.inst.*?AsyncPGInstrumentor\(\)\.instrument\(\)", tr, re.S)[0]
T["CODE_TWO"] = esc("\n".join(l[4:] for l in two.split("\n")))

# section 6
hop = next(s["id"] for s in ts["spans"] if s["name"] == "call the model")
T["TS_PARENT"] = hop
ml = r["model_line"][0]
assert ts["trace_id"] in json.dumps(ml), ml
if "traceparent" in ml:
    assert ml["traceparent"] == f"00-{ts['trace_id']}-{hop}-01", ml
# Postgres reports a wait 1 s after it began: the lines that belong to our statement (l12_extract.py finds them by time)
w = x["wait"]
assert abs(w["off_ms"]) < 60, w
T["PG_WAIT"] = esc(w["lines"][0]) + "\n" + esc(re.sub(r"Wait queue: .*", "...", w["lines"][1]))
T["PG_GOT"] = esc(w["got"])
assert w["got_at"] - w["due"] > 1 and "UPDATE credits" in w["lines"][3]
T["PG_WAITER"], T["PG_HOLDER"], T["PG_CONN"] = re.search(r"process (\d+) still waiting", w["lines"][0])[1], w["holder"], esc(w["connected"])
T["PG_TX"] = re.search(r"on transaction (\d+)", w["lines"][0])[1]
assert "credit-topup" in w["connected"]
job = w["job"]
assert abs(w["job_off_ms"]) < 60 and job["seconds"] > 5, w
hms = lambda t, d=1: datetime.fromtimestamp(t + .5 / 10 ** d, timezone.utc).strftime("%H:%M:%S.%f")[:9 + d]
jend = datetime.fromisoformat(job["time"]).timestamp()
ft = w["arrived"] + D["ts"]["end"] / 1000
T.update(TL_ARR=hms(w["arrived"], 3), TL_UPD=hms(w["update_start"], 3), TL_WAIT=f1(w["got_at"] - w["update_start"]), TL_JOB0=hms(jend - job["seconds"]), TL_JOB1=hms(jend), TL_AFTER=n0((ft - w["got_at"]) * 1000))
z = jend - job["seconds"]
D["tl"] = {"job": [0, round(jend - z, 3)], "arr": round(w["arrived"] - z, 3), "upd": round(w["update_start"] - z, 3), "due": round(w["due"] - z, 3), "got": round(w["got_at"] - z, 3), "ft": round(ft - z, 3),
           "clock": hms(z), "waiter": T["PG_WAITER"], "holder": T["PG_HOLDER"], "conn": w["connected"][11:23]}
assert 0 < D["tl"]["upd"] < D["tl"]["got"], D["tl"]
assert str(job["db_pid"]) == T["PG_HOLDER"]
T["JOB_LINE"], T["JOB_S"], T["JOB_S1"] = esc(json.dumps(job)), f1(job["seconds"]), f1(r["job_batches"]["1"]["p50"])

# section 7
NAME = [("off", "nothing"), ("watch", "metrics and the log line"), ("traces", "and every trace"), ("traces_10", "and 1 trace in 10")]
cell = lambda v, q: med(z["ms"][q] for z in cost[v])
T["COST_ROWS"] = "\n".join(f'<tr><td>{b}</td><td class="n">{f2(cell(a, "p50"))} ms</td><td class="n">{f2(cell(a, "p99"))} ms</td></tr>' for a, b in NAME)
D["cost"] = [{"name": b, "p50": [z["ms"]["p50"] for z in cost[a]], "p99": [z["ms"]["p99"] for z in cost[a]]} for a, b in NAME]
T["CW_P50"], T["CT_P50"] = f2(cell("watch", "p50") - cell("off", "p50")), f2(cell("traces", "p50") - cell("watch", "p50"))
per_read = med(z["spans"] / 4300 for z in cost["traces"])
T["SPANS_READ"] = n0(per_read)
per_send = len(tn["spans"])
T["SPANS_SEND"] = n0(per_send)
T["SPANS_BUSY"] = n0(round(222 * per_send + 888 * per_read, -2))
T["COST_RUNS"] = "".join(f'<tr><td>{b}</td>' + "".join(f'<td class="n">{f2(z["ms"]["p50"])} / {f2(z["ms"]["p99"])}</td>' for z in cost[a]) +
                         f'<td class="n">{", ".join(str(z["over_2ms"]) for z in cost[a])}</td><td class="n">{", ".join(str(z["over_2ms_during_export"]) for z in cost[a])}</td></tr>' for a, b in NAME + [("traces_switch", "every trace, threads swap after 0.2 ms")])
tc = cost["traces"]
low = lambda k, q: min(z["ms"][q] for z in cost[k])
T["WATCH_P99"], T["OFF_P99"] = f2(cell("watch", "p99")), f2(cell("off", "p99"))
T["CT_P99"], T["C10_P99"] = f2(cell("traces", "p99")), f2(cell("traces_10", "p99"))
T["CTT_P50"], T["C10_P50"] = f2(cell("traces", "p50")), f2(cell("traces_10", "p50"))
j = r["jaeger_over_4s"]
T["JG_N"], T["JG_SLOW"], T["JG_OF"] = n0(j["traces"]), n0(j["of_messages_over_2s"]), n0(j["messages_over_2s"])
print("jaeger", j)
assert j["of_messages_over_2s"] == j["messages_over_2s"]
assert all(z["ms"]["p99"] > 4 for z in tc) and max(z["ms"]["p99"] for z in cost["off"] + cost["watch"]) < 4
assert all(a["ms"]["p99"] < b["ms"]["p99"] for a, b in zip(cost["traces_10"], tc))
T["EXP_MS"], T["EXP_N"] = n0(med(z["export_ms"]["p50"] for z in tc)), n0(sum(z["spans"] for z in tc) / sum(z["exports"] for z in tc))
of_slow = sum(z["over_2ms_during_export"] for z in tc) / sum(z["over_2ms"] for z in tc)
of_all = sum(z["during_export"] for z in tc) / 12000
slow0, slow1, slow2 = (sum(z["over_2ms"] for z in cost["watch"]), sum(z["over_2ms"] for z in tc), sum(z["over_2ms_during_export"] for z in tc))
T["S0"], T["S1"], T["S2"] = n0(slow0), n0(slow1), n0(slow2)
assert all(.3 < v / slow1 < .37 for v in (slow0, slow2, slow1 - slow0 - slow2))       # "a third" three times
assert .3 < of_slow < .4 and .015 < of_all < .025, (of_slow, of_all)      # "about a third", "2 in 100"

# section 8
ru = load("rules")["cases"]
share = ru["incident"]["share"]
T.update(BAD_PCT=f1(100 * sB / nB) + "%", BURN=n0(sB / nB / .001), BURN_DAYS=f1(30 / (sB / nB / .001)), INC_FIRE=n0(ru["incident"]["fires_at"]), LEAK_DAYS=n0(30 / (ru["leak"]["share"] / .001)))
assert ru["blip"]["fires_at"] is None and ru["leak"]["fires_at"] is None and ru["gone_MessagesBurnBudgetFast"]["fires_at"] is None
mins = lambda v: "1 minute" if v == 1 else f"{v} minutes"
rows_all = [f"<tr><td>{a}</td><td class=\"n\">{b}</td><td>{c}</td><td class=\"n\">{d}</td></tr>" for a, b, c, d in [
    ("Our fault, if it went on for 2 hours", n0(ru["incident"]["burn"]), mins(ru["incident"]["fires_at"]), f1(100 * ru["incident"]["budget_spent_when_paged"]) + "%"),
    ("All messages fail for 30 minutes", "1,000", mins(ru["outage"]["fires_at"]), f1(100 * ru["outage"]["budget_spent_when_paged"]) + "%"),
    ("All messages fail for 30 seconds", "1,000", "never", f"{f1(100 * ru['blip']['budget_spent'])}% in all"),
    ("A slow leak: 0.5% fail, for hours", "5", "never", "all of it, in " + T["LEAK_DAYS"] + " days"),
    ("A release restarts the app, then every message gets a 500", "1,000", mins(ru["bad_release"]["fires_at"]), f1(1000 * ru["bad_release"]["fires_at"] / 432) + "%"),
    ("3 of 100 messages are refused with 402: no credits left", "0", "never", "none"),
    ("The app is dead and reports nothing", "none", f"never; the second rule: {mins(ru['gone_AppNotReporting']['fires_at'])}", "unknown")]]
assert .1 <= 100 * 24 * 2 / 43200 < .15
T["RULE_ROWS"] = "\n".join(r.rsplit("<td", 1)[0] + "</tr>" for r in rows_all[:4])      # the lesson: without the budget column
T["RULE_ROWS2"] = "\n".join(rows_all)
assert T["N_OWN"] == str(3 * 17 + 1)
assert all(ru[k]["n"] == 0 for k in ("hang", "hang_AppNotReporting", "seven_of_eight_dead_AppNotReporting"))
assert 14.4 * 60 / float(T["BURN"]) == float(T["INC_FIRE"])
T["RULE_LINES"] = str(len(open(f"{HERE}/rules.yml").read().splitlines()))
rl = open(f"{HERE}/rules.yml").read()
cut = lambda t: esc("\n".join(l[6:] for l in t.rstrip().split("\n")))
one, two_ = rl.index("      - alert: MessagesBurn"), rl.index("      - alert: AppNotReporting")
T["CODE_RULE"], T["CODE_RULE2"] = cut(rl[one:two_]), cut(rl[two_:])
T["CODE_SHARE"] = esc("\n".join(l[10:] for l in re.search(r"bad_share:1h\n +expr: \|\n(.*?)\n +- alert", rl, re.S)[1].split("\n")))
assert ru["refused"]["fires_at"] is None and ru["no_traffic"]["fires_at"] is None and ru["bad_release"]["n"] > 200
T["REF_AT"], T["OLD_LAST"], T["QUIET_AT"] = str(ru["refused_counted_as_failures"]["fires_at"]), str(ru["bad_release_without_vector0"]["last"]), str(ru["quiet_night"]["fires_at"])
sh = lambda y: 1000 * slow(y) / len(y["cut"]["B"]) * 2 / 43200
T["INC_BUDGET"] = f1(100 * sh(x))
T["BURN_LEFT"] = f1(30 / 14.4)
D["rules"] = {k: {"share": ru[k]["share"], "minutes": ru[k]["minutes"]} for k in ("incident", "outage", "blip", "leak")}

os.makedirs(os.path.join(SRC, "out"), exist_ok=True)
json.dump({"repeat": K, "tokens": T}, open(os.path.join(SRC, "out", "l12.json"), "w"), indent=1)
open(os.path.join(SRC, "parts", "22b_js_l12_data.js"), "w").write("// written by src/lab/l12_data.py from src/runs/\nwindow.L12=" + json.dumps(D, separators=(",", ":")) + ";\n")
for k, v in T.items():
    if len(v) < 60:
        print(k, "=", v)
