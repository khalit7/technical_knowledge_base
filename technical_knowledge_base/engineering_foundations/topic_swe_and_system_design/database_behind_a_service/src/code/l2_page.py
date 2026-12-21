"""Lesson 2's page data: reads this page's runs (src/runs/l2_*.json, written by src/lab/l2_runs.py) and writes
  out/l2.json          {"tokens": {NAME: text}}: every measured number the page's prose quotes, filled into @NAME@ by build.sh
  parts/22_js_dbs_data.js   window.DBS, the figures' data
Every value is the median of the three repeats unless the name says otherwise; nothing here is typed by hand."""
import html
import json
import os
import statistics as st

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
RUNS = os.path.join(SRC, "runs")


def load(n):
    return json.load(open(os.path.join(RUNS, f"l2_{n}.json")))


def med(xs):
    return st.median(xs)


def f(v, d=1):
    """Format with thousands separators and d decimals (half-up on the printed value is fine for rough timings)."""
    if d == 0:
        return f"{round(v):,}"
    return f"{v:,.{d}f}"


def g(v):
    """Two significant decimals for small times, one for medium, none for large."""
    if v < 1:
        return f"{v:.3f}".rstrip("0").rstrip(".") if v < 0.1 else f"{v:.2f}"
    if v < 10:
        return f"{v:.2f}"
    if v < 100:
        return f"{v:.1f}"
    return f(v, 0)


T, DATA = {}, {}

# ------------------------------------------------------------------ tx
tx = load("tx")["repeats"]
for mode in ("naive", "forupdate", "atomic", "serializable"):
    M = mode.upper()
    T[f"L_{M}_CHARGED"] = f(med([r[f"last_{mode}"]["charged"] for r in tx]), 0)
    T[f"L_{M}_FINAL"] = f(med([r[f"last_{mode}"]["final_balance"] for r in tx]), 0)
    T[f"B_{M}_LOST"] = f(med([r[f"busy_{mode}"]["lost_updates"] for r in tx]), 0)
    T[f"B_{M}_WALL"] = f(med([r[f"busy_{mode}"]["wall_ms"] for r in tx]), 0)
    T[f"B_{M}_RETRIES"] = f(med([r[f"busy_{mode}"]["retries"] for r in tx]), 0)
_fb = sorted(r["last_naive"]["final_balance"] for r in tx)
T["L_NAIVE_FINALS"] = ", ".join(str(x) for x in _fb[:-1]) + f" and {_fb[-1]}"
T["L_NAIVE_TAKEN"] = f(med([10 - r["last_naive"]["final_balance"] for r in tx]), 0)
T["L_NAIVE_LOST"] = f(med([r["last_naive"]["lost_updates"] for r in tx]), 0)
T["L_NAIVE_FREE"] = f(med([r["last_naive"]["charged"] - (10 - r["last_naive"]["final_balance"]) for r in tx]), 0)
gave_up = [r["busy_serializable"]["codes"].get("409", 0) for r in tx]
ser_l_retries = [r["last_serializable"]["retries"] for r in tx]
T["A_TX0_TAKEN"] = f(med([r["atomicity"]["tx0"]["credits_taken"] for r in tx]), 0)
T["A_TX0_STORED"] = f(med([r["atomicity"]["tx0"]["messages_stored"] for r in tx]), 0)
T["A_TX1_TAKEN"] = f(med([r["atomicity"]["tx1"]["credits_taken"] for r in tx]), 0)
T["A_TX1_STORED"] = f(med([r["atomicity"]["tx1"]["messages_stored"] for r in tx]), 0)
naive_final = sorted(r["last_naive"]["final_balance"] for r in tx)
T["FIX_READING"] = (
    f"Read it row by row. The broken handler charged every one of the 50 (the three repeats ended at balances of "
    f"{', '.join(map(str, naive_final))}), and on the busy row it lost {T['B_NAIVE_LOST']} of 200 updates: 200 spends were "
    f"charged and the balance fell by only {200 - int(T['B_NAIVE_LOST'].replace(',', ''))}. All three fixes were exact in every repeat: "
    f"10 charged and a balance of 0; no update lost. Their costs differ. The row lock and the one statement cost about the same "
    f"here ({T['B_FORUPDATE_WALL']} and {T['B_ATOMIC_WALL']} ms for all 200, against {T['B_NAIVE_WALL']} ms for the broken handler): "
    f"requests for one row take turns either way, and the one statement takes its turn in one round trip instead of four (BEGIN, SELECT, UPDATE, COMMIT). "
    f"Serializable needed {T['B_SERIALIZABLE_RETRIES']} retries for 200 requests, and even with up to 20 retries each, "
    f"{min(gave_up)} to {max(gave_up)} of the 200 gave up in each repeat: the lab copy's handler answered them 409 (conflict: the request was not done; try again), and charged nothing: they were refused, so charging them nothing was right, and no update was lost. On a row everyone writes, serializable fails "
    f"and retries constantly. Its strength is elsewhere, in rules that span several rows: picture a couple with two accounts and one rule, that the two together never go below zero. With 100 in each, two withdrawals of 150 arrive at once, one from each account; each reads both balances, sees 200, and goes ahead, and the pair ends at -100. Neither locking the row each one writes nor a conditional UPDATE sees this, since each writes a different row; serializable does, and so does locking both rows while reading the sum (<code>SELECT ... FOR UPDATE</code> on both) (this anomaly, write skew, is measured on the Databases topic's Transactions and concurrency page).")
T["FIX_WHY"] = (
    "A row lock makes the requests for one row run one at a time from the read to the commit, so its cost is that line: "
    "each waits for the transactions ahead of it, about three round trips each (from the SELECT to the COMMIT). The single statement takes the same lock "
    "for one statement only, so its line moves faster. The broken handler takes no lock when it reads, but its UPDATE still takes the row's lock and waits for the writer ahead, and it sends the same four round trips as the row lock; why it came out slower than the row lock these runs did not measure. Serializable makes no one wait at the read; instead it lets "
    "transactions run and refuses the ones that turn out to conflict, so the work of a refused attempt is thrown away "
    f"and repeated: cheap when conflicts are rare, expensive on a hot row (here {T['B_SERIALIZABLE_RETRIES']} retries for 200 "
    f"requests, and in the 50-at-10 case {min(ser_l_retries)} to {max(ser_l_retries)}).")
rows = ['<tr><th>Repeat</th><th>Handler</th><th>Last credits: charged / final balance</th><th>Busy row: lost / retries / gave up</th><th>Busy row: all 200 answered in</th></tr>']
for i, r in enumerate(tx):
    for m in ("naive", "forupdate", "atomic", "serializable"):
        L, B = r[f"last_{m}"], r[f"busy_{m}"]
        rows.append(f'<tr><td>{i + 1}</td><td>{m}</td><td class="n">{L["charged"]} / {L["final_balance"]}</td>'
                    f'<td class="n">{B["lost_updates"]} / {B["retries"]} / {B["codes"].get("409", 0)}</td><td class="n">{f(B["wall_ms"], 0)} ms</td></tr>')
T["ADV_TX_ROWS"] = "\n".join(rows)
DATA["tx"] = {m: {"lost": med([r[f"busy_{m}"]["lost_updates"] for r in tx])} for m in ("naive", "forupdate", "atomic", "serializable")}
DATA["atom"] = {"tx0": [int(T["A_TX0_TAKEN"]), int(T["A_TX0_STORED"])], "tx1": [int(T["A_TX1_TAKEN"]), int(T["A_TX1_STORED"])]}

# ------------------------------------------------------------------ index
if os.path.exists(os.path.join(RUNS, "l2_index.json")):
    ix = load("index")["repeats"]
    ex_with = med([med([e["exec_ms_median"] for e in r["with"]["explain"]]) for r in ix])
    ex_wo = med([med([e["exec_ms_median"] for e in r["without"]["explain"]]) for r in ix])
    T["I_IDX_MS"], T["I_SEQ_MS"] = g(ex_with), g(ex_wo)
    rr = ex_wo / ex_with
    T["I_RATIO"] = f(round(rr, -len(str(int(rr))) + 1), 0)   # one significant figure: the with-index time is 0.006 ms, rounded
    T["I_APP_DB"] = g(med([r["without"]["seq"]["db"]["p50"] for r in ix]))

    def bufs(plan):
        line = plan.split("\n")[1]
        n = 0
        for part in ("hit=", "read="):
            if part in line:
                n += int(line.split(part)[1].split()[0])
        return n
    T["I_BUF_WITH"] = f(med([med([bufs(e["plan"]) for e in r["with"]["explain"]]) for r in ix]), 0)
    pgs = load("pages")["repeats"][0]
    per = [pgs[k] for k in ("1", "25000", "100000")]
    assert all(x == per[0] for x in per) and sum(per[0][k] for k in ("messages_conversation", "table messages", "conversations_pkey", "table conversations")) == int(T["I_BUF_WITH"]), per
    T["PG_MC"], T["PG_MT"] = str(per[0]["messages_conversation"]), str(per[0]["table messages"])
    T["PG_CP"], T["PG_CT"] = str(per[0]["conversations_pkey"]), str(per[0]["table conversations"])
    T["I_BUF_WITHOUT"] = f(med([med([bufs(e["plan"]) for e in r["without"]["explain"]]) for r in ix]), 0)
    T["I_APP_WITH"] = g(med([r["with"]["seq"]["total"]["p50"] for r in ix]))
    T["I_APP_WITHOUT"] = g(med([r["without"]["seq"]["total"]["p50"] for r in ix]))
    T["I_RPS_WITH"] = f(med([r["with"]["closed8"]["rps"] for r in ix]), 0)
    T["I_RPS_WITHOUT"] = f(med([r["without"]["closed8"]["rps"] for r in ix]), 0)
    core = 2000 / med([r["without"]["closed8"]["rps"] for r in ix])
    T["I_CORE_MS"] = f"{core:.1f}"
    T["I_C8_EST"] = f(8 * core / 2, 0)
    T["I_C8_P50"] = f(med([r["without"]["closed8"]["latency_ms"]["p50"] for r in ix]), 0)
    T["I_TABLE_MB"] = f(ix[0]["with"]["table_bytes"] / 2**20, 0)
    T["I_IDX_MB"] = f(ix[0]["with"]["index_bytes"] / 2**20, 0)
    T["I_INS_WITH"] = g(med([med(r["with"]["insert_100k_s"]) for r in ix]))
    T["I_INS_WITHOUT"] = g(med([med(r["without"]["insert_100k_s"]) for r in ix]))
    T["I_BUILD_MS"] = f(med([r["build"]["build_s"] for r in ix]) * 1000, 0)
    T["PLAN_WITH"] = html.escape(ix[1]["with"]["explain"][0]["plan"])
    T["PLAN_WITHOUT"] = html.escape(ix[1]["without"]["explain"][0]["plan"])
    rows = ['<tr><th>Repeat</th><th>Inside Postgres: with / without</th><th>App read p50: with / without</th><th>Reads a second: with / without</th><th>Index build</th></tr>']
    for i, r in enumerate(ix):
        rows.append(f'<tr><td>{i + 1}</td><td class="n">{g(med([e["exec_ms_median"] for e in r["with"]["explain"]]))} / '
                    f'{g(med([e["exec_ms_median"] for e in r["without"]["explain"]]))} ms</td>'
                    f'<td class="n">{g(r["with"]["seq"]["total"]["p50"])} / {g(r["without"]["seq"]["total"]["p50"])} ms</td>'
                    f'<td class="n">{f(r["with"]["closed8"]["rps"], 0)} / {f(r["without"]["closed8"]["rps"], 0)}</td>'
                    f'<td class="n">{f(r["build"]["build_s"] * 1000, 0)} ms</td></tr>')
    T["ADV_IDX_ROWS"] = "\n".join(rows)
    DATA["idx"] = {"pg": [ex_with, ex_wo], "app": [med([r["with"]["seq"]["total"]["p50"] for r in ix]),
                                                   med([r["without"]["seq"]["total"]["p50"] for r in ix])],
                   "plans": {"with": ix[1]["with"]["explain"][0]["plan"], "without": ix[1]["without"]["explain"][0]["plan"]}}

# ------------------------------------------------------------------ plan (which plan the prepared read gets)
pn = load("plan")["repeats"]
T["G_LEVELS"] = f(med([r["btree_level_600k"] for r in pn]) + 1, 0)
T["G_FIRST5"] = g(med([med(r["prepared_ms"][:5]) for r in pn]))
T["G_AFTER"] = g(med([med(r["prepared_ms"][5:]) for r in pn]))
ex = lambda t: float(t.split("Execution Time: ")[1].split(" ms")[0])
order = sorted(range(len(pn)), key=lambda i: ex(pn[i]["explain_execute_auto"]))
gp = pn[order[len(pn) // 2]]["explain_execute_auto"]        # the repeat with the median time
step = [l for l in gp.split("\n") if "on messages" in l][0].strip().lstrip("-> ").split("  (")[0]
removed = [l for l in gp.split("\n") if "Rows Removed by Filter" in l]
T["G_PLAN_DESC"] = (f"<code>{html.escape(step)}</code>, with <code>conversation_id = $1</code> only as a filter: it walks the "
                    f"table by its primary key, newest message first, testing each row; for conversation 1 it read and threw away "
                    f"{f(int(removed[0].split(':')[1]), 0)} rows, in {g(med([ex(r['explain_execute_auto']) for r in pn]))} ms "
                    f"(median of three repeats).")
cost = lambda t: float(t.split("\n")[0].split("..")[1].split(" ")[0])
T["G_GEN_COST"] = f(med([cost(r["explain_execute_auto"]) for r in pn]), 0)
T["G_CUSTOM_COST"] = f(med([cost(r["explain_literal"]) for r in pn]), 0)
T["G_FORCED20_MS"] = g(med([ex(r["explain_forced_generic_limit20"]) for r in pn]))
T["G_FORCEDP_MS"] = g(med([ex(r["explain_forced_generic_limit_param"]) for r in pn]))
T["G_FORCED20_SEQ"] = "yes" if all("Seq Scan" in r["explain_forced_generic_limit20"] for r in pn) else "NO"
T["G_FORCEDP_PKEY"] = "yes" if all("messages_pkey" in r["explain_forced_generic_limit_param"] for r in pn) else "NO"
T["G_PLAN_TEXT"] = html.escape(gp)
T["G_FORCED20_TEXT"] = html.escape(pn[order[len(pn) // 2]]["explain_forced_generic_limit20"])
T["G_LITERAL_TEXT"] = html.escape(pn[len(pn) // 2]["explain_literal"])

# ------------------------------------------------------------------ pool and hold
if os.path.exists(os.path.join(RUNS, "l2_pool.json")):
    pl = load("pool")["repeats"]
    T["P_CONNECT"] = g(med([r["connect"]["connect_ms"]["p50"] for r in pl]))
    T["P_SELECT1"] = g(med([r["connect"]["select1_reused_ms"]["p50"] for r in pl]))
    sp, sn = med([r["seq_pool"]["total"]["p50"] for r in pl]), med([r["seq_new"]["total"]["p50"] for r in pl])
    rp, rn = med([r["closed8_pool"]["rps"] for r in pl]), med([r["closed8_new"]["rps"] for r in pl])
    T["P_SEQ_POOL"], T["P_SEQ_NEW"], T["P_RPS_POOL"], T["P_RPS_NEW"] = g(sp), g(sn), f(rp, 0), f(rn, 0)
    T["P_SEQ_RATIO"] = f(sn / sp, 0)
    cqc = med([r["connect"]["connect_query_close_ms"]["p50"] for r in pl])
    T["P_CQC"] = g(cqc)
    T["P_GAP"] = f"{float(g(sn)) - float(g(cqc)):.1f}"
    T["P_RPS_SHARE"] = f(100 * rn / rp, 0)
    T["P_CAP"] = f(med([r["capacity"]["rps"] for r in pl]), 0)
    rows, series = [], {"p50": [], "p99": [], "p99lim": [], "ok": []}
    for share in (0.5, 0.8, 0.9, 0.95, 1.0, 1.1):
        a = [x for r in pl for x in r["load"] if x["share"] == share and x["acquire_timeout_ms"] == 0]
        b = [x for r in pl for x in r["load"] if x["share"] == share and x["acquire_timeout_ms"] == 100]
        p50, p99 = med([x["latency_ok_ms"]["p50"] for x in a]), med([x["latency_ok_ms"]["p99"] for x in a])
        acq = med([x["acquire_ok_ms"]["p99"] for x in a])
        ok, p99l = med([x["success"] for x in b]), med([x["latency_ok_ms"]["p99"] for x in b])
        rate = med([x["rate"] for x in a])
        sp99 = [x["latency_ok_ms"]["p99"] for x in a]
        spread = (max(sp99) - min(sp99)) / p99 if p99 else 0
        rows.append(f'<tr><td>{round(share * 100)}%</td><td class="n">{f(rate, 0)}</td><td class="n">{g(p50)} ms</td>'
                    f'<td class="n">{g(p99)} ms{" (repeats " + g(min(sp99)) + " to " + g(max(sp99)) + ")" if spread > 0.3 else ""}</td>'
                    f'<td class="n">{g(acq)} ms</td><td class="n">{f(ok * 100, 1)}% / {g(p99l)} ms</td></tr>')
        series["p50"].append([share, p50]); series["p99"].append([share, p99]); series["p99lim"].append([share, p99l])
        series["ok"].append([share, ok])
        T[f"P_P99_{round(share * 100)}"] = g(p99)
        T[f"P_ACQ_{round(share * 100)}"] = g(acq)
        T[f"P_OK_{round(share * 100)}"] = f(ok * 100, 1)
        T[f"P_WAITED_{round(share * 100)}"] = f(med([x["share_waited_over_1ms"] for x in a]) * 100, 0)
        T[f"P_P50_{round(share * 100)}"] = g(p50)
    T["P_ROWS"] = "\n".join(rows)
    rows = ['<tr><th>Repeat</th><th>Capacity</th>' + "".join(f"<th>{round(x * 100)}%</th>" for x in (0.5, 0.8, 0.9, 0.95, 1.0, 1.1)) + '</tr>']
    for i, r in enumerate(pl):
        cells = []
        for share in (0.5, 0.8, 0.9, 0.95, 1.0, 1.1):
            a = [x for x in r["load"] if x["share"] == share and x["acquire_timeout_ms"] == 0][0]
            b = [x for x in r["load"] if x["share"] == share and x["acquire_timeout_ms"] == 100][0]
            cells.append(f'<td class="n">{g(a["latency_ok_ms"]["p99"])} ms / {f(b["success"] * 100, 1)}%</td>')
        rows.append(f'<tr><td>{i + 1}</td><td class="n">{f(r["capacity"]["rps"], 0)}/s</td>' + "".join(cells) + '</tr>')
    T["ADV_POOL_ROWS"] = "\n".join(rows)
    T["P_READING"] = (
        f"At half the pool's capacity a read took about its 20 ms (p50 {T['P_P50_50']} ms) and {T['P_WAITED_50']}% of reads "
        f"waited more than 1 ms for a connection. At 90% the p99 was {T['P_P99_90']} ms, and the p99 of the wait for a "
        f"connection alone was {T['P_ACQ_90']} ms ({T['P_WAITED_90']}% of reads waited more than 1 ms): nothing was wrong with Postgres or the query, the "
        f"requests were queueing for the pool. At 100% the p99 was {T['P_P99_100']} ms; at 110%, more reads arrived than the "
        f"pool could finish, so the line grew for as long as the load lasted, and after 15 s the p99 was {T['P_P99_110']} ms. "
        f"With a 100 ms limit on the wait, the answered reads stayed fast and the rest got a 503 after waiting the full 100 ms, instead of seconds: "
        f"{T['P_OK_100']}% answered at 100%, {T['P_OK_110']}% at 110%.")
    DATA["pool"] = series
if os.path.exists(os.path.join(RUNS, "l2_hold.json")):
    hd = load("hold")["repeats"]
    for h in (0, 1):
        k = f"hold{h}"
        T[f"H{h}_OK"] = f"{f(med([r[k]['ok'] for r in hd]), 0)} of {f(med([r[k]['sent'] for r in hd]), 0)}"
        T[f"H{h}_P50"] = f"{med([r[k]['latency_ms']['p50'] for r in hd]) / 1000:.2f}"
        T[f"H{h}_P99"] = f"{med([r[k]['latency_ms']['p99'] for r in hd]) / 1000:.2f}"
        T[f"H{h}_FIRST"] = f"{med([r[k]['first_third_p50_ms'] for r in hd]) / 1000:.2f}"
        T[f"H{h}_LAST"] = f"{med([r[k]['last_third_p50_ms'] for r in hd]) / 1000:.2f}"
    T["H_READING"] = (
        f"Borrowing twice, every message took about the reply's time, {T['H0_P50']} s, from the first to the last. Holding "
        f"the connection, 6 messages a second asked for more than the pool could give (about 4), so the line grew through "
        f"the run: the messages sent in the first third took {T['H1_FIRST']} s at the median, those in the last third "
        f"{T['H1_LAST']} s. Postgres ran the same statements both times; in the second, each of its 10 connections spent "
        f"most of every message idle inside an open transaction, waiting for the model.")
    k = sorted(range(len(hd)), key=lambda i: hd[i]["hold1"]["latency_ms"]["p99"])[len(hd) // 2]   # median p99 when holding
    DATA["hold"] = {"h0": hd[k]["hold0"]["timeline"], "h1": hd[k]["hold1"]["timeline"], "rep": k + 1,
                    "p99": round(hd[k]["hold1"]["latency_ms"]["p99"] / 1000, 2)}
    tail = json.load(open(os.path.join(RUNS, "l2_migrate_tail.json")))["repeats"]
    names = ["first", "second", "third"]
    failed_txt = "; ".join(f"in the {names[i]}, {t['reads_failed']} reads passed the client's 60 s limit first" for i, t in enumerate(tail) if t["reads_failed"]) or "no read passed the client's 60 s limit"
    lags = ", ".join(str(round(t["last_read_finished_s"] - t["change_end_s"])) for t in tail)
    ords = ["first", "second", "third"]
    lag_txt = ", ".join(str(round(t["last_read_finished_s"] - t["change_end_s"])) for t in tail)
    lag_txt = lag_txt.rsplit(", ", 1)[0] + " and " + lag_txt.rsplit(", ", 1)[1]
    failed = [(i, t["reads_failed"]) for i, t in enumerate(tail) if t["reads_failed"]]
    fail_txt = (" In the " + "; in the ".join(f"{ords[i]} repeat, {n} of them gave up at the client's 60 s limit" for i, n in failed) + ".") if failed else ""
    T["M_TAIL"] = (f"<p>While the table was being copied, about {f(med([t['reads_due_during'] for t in tail]), 0)} reads came due (the median of the three repeats). "
                   f"Each waited in the app for one of its 10 connections, and none was answered before the lock was released. "
                   f"The backlog then took {lag_txt} s to clear in the three repeats.{fail_txt}</p>")

# ------------------------------------------------------------------ migrate
def cn(n):
    """SQL in code type; the two lock-queue rows are words."""
    return f"<code>{n}</code>" if n.split(',')[0].isupper() or n.startswith('ADD COLUMN') or n.startswith('CREATE') else n


NAMES = {"add_nullable": ("ADD COLUMN, no default", "metadata only"),
         "add_const": ("ADD COLUMN ... NOT NULL DEFAULT false", "metadata only (constant default)"),
         "add_volatile": ("ADD COLUMN ... DEFAULT gen_random_uuid()", "copies every row; reads and writes wait"),
         "index": ("CREATE INDEX", "builds the index; writes wait, reads continue"),
         "index_conc": ("CREATE INDEX CONCURRENTLY", "builds it while writes continue"),
         "queue": ("ADD COLUMN, behind a long transaction", "metadata only, but waits for its lock"),
         "queue_timeout": ("the same, giving up after 500 ms and retrying", "waits at most 0.5 s each try, retries each second")}
if os.path.exists(os.path.join(RUNS, "l2_migrate.json")):
    mg = load("migrate")["repeats"]
    T["M_ROWS"] = f(mg[0]["table"]["rows"], 0)
    T["G_LEVELS_6M"] = f(med([r["table"]["btree_level_6m"] for r in mg]) + 1, 0)
    T["M_FOREIGN"] = "none" if not any(r["table"]["foreign_before"] or r["table"]["foreign_after"] for r in mg) else "SOME"
    io = {v: (med([r[v]["io"]["heap_blks_read"] for r in mg]), med([r[v]["io"]["heap_blks_hit"] for r in mg])) for v in ("add_nullable", "add_volatile")}
    T["M_IO"] = (f"<p>Why it cleared so much more slowly than the app usually answers was not measured. One possible reason: "
                 f"Postgres keeps recently used table pages in memory, its shared buffers ({mg[0]['table']['shared_buffers']} here), "
                 f"and the rewrite wrote a new copy of the table, larger than the old one's {f(mg[0]['table']['table_bytes'] / 2**20, 0)} MiB "
                 f"since every row gained a column, so the waiting reads may have had to fetch its pages from outside the shared buffers (from the operating system's cache or the disk). The page counters the "
                 f"run kept could not test this, because they also counted the clean-up after each change, a <code>VACUUM</code> "
                 f"(Postgres's pass that reclaims the space of old row versions), which reads the whole table.</p>"
                 f"<p>The lab checked for other containers on the machine before and after each repeat and found none; it did not check "
                 f"during them, so the difference between repeats is most likely, but not certainly, the change's own.</p>")
    rows = []
    DATA["mig"] = {}
    for v, (name, what) in NAMES.items():
        ddl = med([r[v]["ddl_s"] for r in mg])
        rmax, wmax = med([r[v]["reads_max_ms"] for r in mg]), med([r[v]["writes_max_ms"] for r in mg])
        T[f"M_{v.upper()}_DDL_MS"] = g(ddl * 1000)
        T[f"M_{v.upper()}_RMAX"] = g(rmax)
        T[f"M_{v.upper()}_WMAX"] = g(wmax)
        took = f"{g(ddl * 1000)} ms" if ddl < 1 else f"{ddl:.1f} s"
        ds = [r[v]["ddl_s"] for r in mg]
        if ddl >= 1 and (max(ds) - min(ds)) / ddl > 0.3:
            took += f" ({min(ds):.1f} to {max(ds):.1f})"
        if v == "queue_timeout":
            evs = mg[1][v]["events"]
            tries = [e for e in evs if e[0] in ("ddl_gave_up", "ddl_done")]
            took = f"{len(tries)} tries over {tries[-1][2] - tries[0][1]:.1f} s"
        ks = sorted(range(len(mg)), key=lambda i: mg[i][v]["reads_over_100ms"])[len(mg) // 2]   # the repeat with the median count
        slow, nr = mg[ks][v]["reads_over_100ms"], mg[ks][v]["n_reads"]
        ms_s = lambda x: f"{g(x)} ms" if x < 1000 else f"{x / 1000:.1f} s"
        rows.append(f'<tr><td>{cn(name)}</td><td>{what}</td><td class="n">{took}</td><td class="n">{ms_s(rmax)}</td>'
                    f'<td class="n">{ms_s(wmax)}</td><td class="n">{f(slow, 0)} of {f(nr, 0)}</td></tr>')
        k = sorted(range(len(mg)), key=lambda i: mg[i][v]["ddl_s"])[len(mg) // 2]   # the repeat with the median change time
        x = mg[k][v]
        DATA["mig"][v] = {"name": name, "what": what, "r": x["read_max_per_100ms"], "w": x["write_max_per_100ms"],
                          "events": x["events"], "rep": k + 1, "took": (f"{g(x['ddl_s'] * 1000)} ms" if x["ddl_s"] < 1 else f"{x['ddl_s']:.1f} s"),
                          "rmax": x["reads_max_ms"], "wmax": x["writes_max_ms"]}
    T["M_ROWS_TABLE"] = "\n".join(rows)
    DATA["migRows"] = T["M_ROWS"]
    ev = mg[1]["queue_timeout"]["events"]
    qa = [e for e in ev if e[0] == "ddl_gave_up"]
    done = [e for e in ev if e[0] == "ddl_done"][0]
    commit = [e for e in ev if e[0] == "long_tx_commit"][0]
    spare = [([e for e in r["queue_timeout"]["events"] if e[0] == "long_tx_commit"][0][1],
              [e for e in r["queue_timeout"]["events"] if e[0] == "ddl_done"][0][1]) for r in mg]
    qe = [r["queue"]["events"] for r in mg]
    T["M_LONG_BEGIN"] = f"{med([[e for e in q if e[0] == 'long_tx_begin'][0][1] for q in qe]):.1f}"
    T["M_LONG_END"] = f"{med([[e for e in q if e[0] == 'long_tx_commit'][0][1] for q in qe]):.1f}"
    T["M_ALTER_AT"] = f"{med([[e for e in q if e[0] == 'ddl_done'][0][1] for q in qe]):.1f}"
    T["M_QUEUE_READING"] = (
        f"The slowest read waited {g(med([r['queue']['reads_max_ms'] for r in mg]) / 1000)} s and "
        f"{f(med([r['queue']['reads_over_100ms'] for r in mg]), 0)} reads took over 100 ms, for a change that by itself needs "
        f"{T['M_ADD_NULLABLE_DDL_MS']} ms. With a lock timeout (<code>SET lock_timeout = '500ms'</code>: a statement that has waited this long for a lock gives up with an error) the change gave up after half a second, "
        f"let the queue through, and tried again a second later: {len(qa)} attempts gave up, and the attempt started at "
        f"{done[1]:.1f} s got its lock when the long transaction ended at {commit[1]:.1f} s (the same in every repeat). "
        f"Each stall lasted about the half second of one try: the slowest read waited {g(med([r['queue_timeout']['reads_max_ms'] for r in mg]))} ms.")
    T["M_QUEUE_SPARE"] = (f"With the lock timeout, the try that succeeded got its lock {g(min((0.5 - (cm - dn)) * 1000 for cm, dn in spare))} to "
                          f"{g(max((0.5 - (cm - dn)) * 1000 for cm, dn in spare))} ms before its half second would have run out; a slightly longer "
                          f"transaction and it would have given up a third time.")
    rows = ['<tr><th>Change</th>' + "".join(f"<th>Repeat {i + 1}</th>" for i in range(len(mg))) + '</tr>']
    for v, (name, what) in NAMES.items():
        rows.append(f'<tr><td>{cn(name)}</td>' + "".join(
            f'<td class="n">{g(r[v]["ddl_s"] * 1000)} ms; {g(r[v]["reads_max_ms"])}; {g(r[v]["writes_max_ms"])} ms</td>' for r in mg) + '</tr>')
    T["ADV_MIG_ROWS"] = "\n".join(rows)
    vd = sorted(r["add_volatile"]["ddl_s"] for r in mg)
    T["M_VOL_RANGE"] = f"{vd[0]:.1f} to {vd[-1]:.1f}"
    T["M_TIMEOUTS"] = ", ".join(f"repeat {i + 1}: {r['add_volatile']['reads_failed']}" for i, r in enumerate(mg))

os.makedirs(os.path.join(SRC, "out"), exist_ok=True)
json.dump({"tokens": T}, open(os.path.join(SRC, "out", "l2.json"), "w"), indent=1, ensure_ascii=False)
with open(os.path.join(SRC, "parts", "22_js_dbs_data.js"), "w") as fh:
    fh.write("// written by src/code/l2_page.py from src/runs/l2_*.json; do not edit by hand\n")
    fh.write("window.DBS=" + json.dumps(DATA, separators=(",", ":")) + ";\n")
print(json.dumps(T, indent=1, ensure_ascii=False)[:3000])
