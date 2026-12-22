"""fl_numbers.py: every number of the Reading tab. Reads runs/fl_*.json (code/fl_run.py), writes out/l12.json ("fill": @@key@@ -> text)
and parts/22_js_l12_data.js (window.L12, for the figures). A run that does not exist yet leaves its keys out, and build.sh stops on them.
`need` lines are the sentences of the page that a measurement could contradict: a false one stops the build."""
import json, os, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.dirname(HERE)
F, D, BAD = {}, {}, []
med = lambda v: st.median(v)
ms = lambda x: f"{x / 1000:.1f} s" if x >= 1000 else f"{x:.0f} ms"
s_ = lambda x: f"{x:.0f} s" if x >= 10 else f"{x:.1f} s"
td = lambda *v: "".join(f'<td class="n">{x}</td>' for x in v)


def need(ok, what):
    if not ok:
        BAD.append(what)


def run(name):
    p = os.path.join(SRC, "runs", f"fl_{name}.json")
    return json.load(open(p)) if os.path.exists(p) else None


# ---- arithmetic written in the prose
need(3 * 1000 + 3 * 1300 == 6900 and 3 * 1000 + 3 * 100 == 3300, "hand case")
need(1000 + 100 * 4 == 1400 and 1000 + 100 * 12 == 2200 and 1000 + 100 * 10 == 2000, "score sums")
need(round(0.099 * 128) == 13 and round(0.099 * 128 / 30 * 512, -2) == round(0.099 * 128 / 266 * 4000, -2) == 200, "w from lesson 6, and from this lesson's own 4,000 tokens")
two = lambda n: med([x["summary"]["out_tok_s"] for x in json.load(open(os.path.join(SRC, "../../distributed_and_disaggregated_serving/src/runs", f"mg_{n}.json")))["c256"]["repeats"]])
F["one256"], F["two256"], F["two_x"] = f"{two('one'):,.0f}", f"{round(two('rep2'), -1):,.0f}", f"{two('rep2') / two('one'):.2f}"
a = 28 * sum(16 * (i + o) for i, o in ((3584, 3584), (3584, 512), (3584, 512), (3584, 3584)))
need(a == 10092544 and round(a * 2 / 1e6, 1) == 20.2 and round(a * 2 / 15.2e9 * 100, 2) == 0.13, "adapter size")
need(round(14 / 120, 2) == 0.12 and round(25 * 14 / 120) == 3, "headroom")
bill = lambda t: 1.39 / (t * 3600) * 1e6
F["bill_full"], F["bill_knee"], F["bill_day"], F["bill_ratio"] = f"{bill(4128):.2f}", f"{bill(12 * 256):.2f}", f"{bill(12 * 256 / 3):.2f}", f"{bill(1024) / bill(4128):.0f}"
D["bill"] = [["256 users, never a pause", bill(4128)], ["12 requests a second, all day", bill(3072)], ["That peak, a third of it on average", bill(1024)]]
F["rt_blocks"] = "3,695"

if R := run("route"):
    if X := run("route_first"):          # repeat 0 of the private conversations ran beside another job's browser checks (2026-12-22, 11:02 to 11:11): its rerun counts
        for pol in R["own"]:
            R["own"][pol][0] = X["own"][pol][0]
    if X := run("route_third"):          # the same for repeat 2 behind the shared prompt (12:19 to 12:29)
        for pol in R["shared"]:
            R["shared"][pol][2] = X["shared"][pol][0]
    m = lambda load, pol, k, part="kept": med([x[part][k] for x in R[load][pol]])
    hit = lambda load, pol: med([sum(r["hits"] for r in x["replicas"].values()) / sum(r["queries"] for r in x["replicas"].values()) for x in R[load][pol]])
    busy = lambda load, pol: med([max(x["all"]["ports"].values()) / x["all"]["n"] for x in R[load][pol]])
    for l, load in (("own", "own"), ("sh", "shared")):
        for p in ("rr", "busy", "cache", "score"):
            F[f"rt_{l}_{p}_p50"], F[f"rt_{l}_{p}_p99"], F[f"rt_{l}_{p}_hit"] = ms(m(load, p, "ttft_p50")), ms(m(load, p, "ttft_p99")), f"{100 * hit(load, p):.0f}%"
            F[f"rt_{l}_{p}_row"] = td(F[f"rt_{l}_{p}_hit"], f"{100 * busy(load, p):.0f}%", F[f"rt_{l}_{p}_p50"], F[f"rt_{l}_{p}_p99"])
            need(all(x["kept"]["failed"] + x["kept"]["cut"] == 0 for x in R[load][p]), f"route {load} {p}: failed requests")
    F["rt_decide"] = f"{med([x['decide_ms_p50'] for x in R['own']['score']]):.1f} ms"
    D["top"] = {p: [m("own", p, "ttft_p50"), m("own", p, "ttft_p99")] for p in ("rr", "busy", "cache", "score")}
    need(hit("own", "cache") > hit("own", "rr") + .1 and m("own", "cache", "ttft_p50") < .8 * m("own", "rr", "ttft_p50"), "following the cache beats taking turns")
    need(m("own", "score", "ttft_p99") < .8 * m("own", "rr", "ttft_p99"), "score beats turns at p99")
    need(busy("shared", "cache") > .6 and m("shared", "score", "ttft_p99") < m("shared", "cache", "ttft_p99"), "longest match piles up behind a shared prompt")
    need(hit("shared", "cache") < min(hit("shared", p) for p in ("rr", "busy", "score")) and hit("shared", "score") > .8 and busy("shared", "cache") > .95, "longest match: everyone on one replica, fewest cache hits")
    qmax = lambda load, pol: [sorted(r["waiting_max"] for r in x["replicas"].values()) for x in R[load][pol]]
    need(all(a < 10 and b > 80 for a, b in qmax("shared", "rr")), "taking turns: one replica queues, the other does not")
    for p in ("rr", "busy", "cache", "score"):
        F[f"rt_{p}_two"] = td(F[f"rt_own_{p}_hit"], F[f"rt_own_{p}_p50"], F[f"rt_own_{p}_p99"], F[f"rt_sh_{p}_hit"], F[f"rt_sh_{p}_p50"], F[f"rt_sh_{p}_p99"])
    side = lambda x: sorted((r["waiting_max"], r["hits"] / r["queries"], r["kv_max"]) for r in x["replicas"].values())   # [free, queued]
    fr, qu = zip(*[side(x) for x in R["shared"]["rr"]]); pc = lambda v: f"{100 * med([x[1] for x in v]):.0f}%"
    need(all(b[2] > .99 and a[2] < .9 and a[1] > b[1] + .1 for a, b in zip(fr, qu)), "in turn: the queued replica has a full cache and finds less in it")
    avg = sum(r["prompt"] for r in R["own"]["score"][0]["replicas"].values()) / R["own"]["score"][0]["all"]["n"]
    need(round(avg) == 2500 and abs(60000 * (1 - hit("own", "cache")) - 11500) < 150 and abs(60000 * (1 - hit("own", "rr")) - 41500) < 150 and hit("own", "cache") > .8, "section 2's reading load")
    need(m("own", "score", "ttft_p50") < 1.1 * m("own", "cache", "ttft_p50"), "score and longest match tie when nothing is shared")
    F["rt_sh_reading"] = (f"<b>With nothing shared, the last two rules tie:</b> each conversation has its own beginning, so following the cache never piles people up. <b>With a shared system prompt the longest match is the worst of all:</b> it sent {100 * busy('shared', 'cache'):.0f}% of the requests to one replica, whose cache, doing the work of two, kept dropping beginnings it needed again. "
        f"<b>In turn</b>, one replica's queue reached {min(b for a, b in qmax('shared', 'rr')):.0f} to {max(b for a, b in qmax('shared', 'rr')):.0f} in each of three runs and the other's never passed {max(a for a, b in qmax('shared', 'rr')):.0f}. The queued one also had a full cache and found {pc(qu)} there against {pc(fr)}: likely a circle, not tested, where falling behind means more to read. <b>The score</b> kept both the cache and the balance.")
    need(all(a > 20 for a, b in qmax("shared", "busy")) and all(a > 15 for a, b in qmax("own", "busy")), "fewest in flight: both replicas queue in every run")
    need(sum(b > 80 and a < 10 for a, b in qmax("own", "rr")) >= 2, "own conversations in turn: the slow tail is a queue")
if R := run("overhead"):
    o = R["overhead"]; F["rt_over_ms"] = f"{max(0, o['score']['ttft_p50'] - o['direct']['ttft_p50']):.1f} ms"

if R := run("util"):
    if X := run("util_low"):             # two of its three repeats ran beside browser checks (12:30 to 12:33)
        R["levels"] |= X["levels"]
    m = lambda r, k: med([x[k] for x in R["levels"][r]]); L = list(R["levels"])
    F["ut_rows"] = "".join(f"<tr><td>{r}</td>" + td(f"{m(r, 'util_mean'):.0f}%", f"{m(r, 'running_mean'):.0f}", f"{m(r, 'waiting_mean'):.0f}", ms(m(r, "ttft_p99"))) + "</tr>" for r in L)
    F["ut_low_rate"], F["ut_low"] = L[0], f"{m(L[0], 'util_mean'):.0f}%"
    F["ut_run12"] = f"{m('12', 'running_mean'):.0f}"
    w14 = sorted(x["waiting_max"] for x in R["levels"]["14"]); need(w14[2] == 38 and w14[1] < 10, "at 14 a second one run of three queued")
    need(m(L[0], "util_mean") > 60, "utilisation is already high at a tenth of the load"); need(m("8", "waiting_mean") < 5 < m("8", "running_mean"), "running rises before waiting")

if R := run("stop"):
    cut = lambda h: med([x["all"]["cut"] for x in R[h]]); inf = lambda h: med([x["events"]["inflight"]["8012"] for x in R[h]])
    gone = lambda h: med([x["events"]["gone"] - x["events"]["at"] for x in R[h]]); fail = lambda h: med([x["all"]["failed"] for x in R[h]])
    need(all(x["all"]["failed"] == 0 for x in R["kill"]), "no later request failed after a kill")
    for h in ("kill", "term", "drain"):
        F[f"st_{h}_inflight"], F[f"st_{h}_cut"], F[f"st_{h}_failed"] = f"{inf(h):.0f}", f"{cut(h):.0f}", f"{fail(h):.0f}"
        F[f"st_{h}_row"] = td(f"{cut(h):.0f} of {inf(h):.0f}", s_(gone(h)))
    need(cut("kill") > 0 and cut("term") > 0 and any(x["events"]["exit_limit_hit"] for x in R["term"]) and all(x["all"]["cut"] + x["all"]["failed"] == 0 for x in R["drain"]), "killed and asked: cut; drained: none")
    tp = med([x["before"]["tpot_p50"] for x in R["drain"]]); F["st_tpot"], F["st_longest"] = f"{tp:.1f} ms", s_(1.024 * tp)

if R := run("hang"):
    n = {h: sum(x["events"]["exit_limit_hit"] for x in R[h]) for h in ("main", "group")}; F["hg_main"], F["hg_group"] = str(n["main"]), str(n["group"])
    need(len(R["main"]) == len(R["group"]) == 10 and n["main"] > n["group"], "ten stops each way, and the main process alone hangs more")
    need(all((x["events"]["alive_3s"] and x["streams"] == {"cut": 30} and x["last_token_s"] < 0.1) == x["events"]["exit_limit_hit"] for h in n for x in R[h]), "a hang: no token after the signal, all 30 streams open until killed")
    need(all(x["events"]["health_3s"] == "ConnectionRefusedError" for h in n for x in R[h]), "health refuses")

if R := run("cold"):
    m = lambda t, k: med([x[k] for x in R[t]])
    for t, k in (("memory", "mem"), ("disk", "disk"), ("first", "first")):
        F[f"cs_{k}_total"] = s_(m(t, "first_token"))
    boot, load, tot = m("memory", "load0"), m("memory", "load1") - m("memory", "load0"), m("memory", "first_token"); comp = m("memory", "init") - m("memory", "load1")
    F["cs_mem_boot"], F["cs_mem_load"], F["cs_mem_comp"], F["cs_mem_open"] = map(s_, (boot, load, comp, tot - boot - load - comp)); F["cs_mem_ttft"] = ms(m("memory", "first_ttft_ms"))
    F["cs_asleep"] = f"{med([z['asleep_gib'] for x in R['sleep'] for z in x['sleep']]):.1f} GiB"
    F["cs_disk_load"] = s_(m("disk", "load1") - m("disk", "load0"))
    need(round(15.2 / (m("disk", "load1") - m("disk", "load0")), 1) in (2.3, 2.4), "effective rate from the SSD")
    F["cs_disk_minus"] = s_(m("disk", "first_token") - tot); F["cs_wake"] = s_(med([z["wake_s"] for x in R["sleep"] for z in x["sleep"]]))
    need(all(x["weights_cached_gb"] < 1 for x in R["disk"]) and all(x["weights_cached_gb"] > 14 for x in R["memory"]), "files on disk / in memory as claimed")
    need(m("disk", "first_token") - tot < .5 * m("disk", "first_token"), "the program's preparation is the larger part")
    # the nograph starts are not used: other compile settings, so the first two of three were still filling their caches (24.6, 21.2, 18.7 s)
    F["cs_graph"] = s_(med([x["graph1"] - x["graph0"] for x in R["memory"]]))
    D["cold"] = [[n] + [m(t, "load0"), m(t, "load1") - m(t, "load0"), m(t, "init") - m(t, "load1"), m(t, "first_token") - m(t, "init")] for n, t in (("Files in memory", "memory"), ("Files on the SSD", "disk"), ("SSD, nothing compiled", "first"))]

if R := run("ramp"):
    m = lambda r, k: med([x["all"][k] for x in R[r]])
    for r in ("waiting", "running", "always"):
        e = [x["events"] for x in R[r]]
        F[f"rp_{r}_row"] = td(*(["", ""] if r == "always" else [s_(med([x["asked"] for x in e])), s_(med([x["healthy"] for x in e]))]), ms(m(r, "ttft_p99")), f"{100 * m(r, 'within_500ms'):.0f}%")
    need(m("running", "ttft_p99") < .7 * m("waiting", "ttft_p99"), "running beats waiting as the signal")
    at = med([6 + 14 * (x["events"]["asked"] - 30) / 120 for x in R["running"]]); F["rp_rate"] = f"{at:.0f} a second"; need(10.5 < at < 11.5, "the running rule fires at about 11 a second")
    q = [v for x in R["waiting"] for g in x["gauges"] for v in [g.get("8011")] if v and v[1] > 1]; need(q and min(v[0] for v in q) >= 250, "a queue forms only when about 256 run")
    F["rp_reading"] = "The first rule asks when the damage has begun, and the queue grows through the whole cold start; the second asks while there is still room."
    D["ramp"] = {r: {"ev": R[r][0]["events"], "g": [[g["t"]] + (g.get("8011") or [None, None])[:2] for g in R[r][0]["gauges"]][::2]} for r in ("waiting", "running")}

if R := run("lora"):
    tok = lambda t, k: med([x["out_tok_s"] for x in R[t][f"u64_k{k}"]]); b = tok("off", 0)
    rows = [("No adapter support", "off", 0), ("Adapter support on, none used", "on8", 0), ("1 adapter", "on8", 1), ("8 adapters, all on the card", "on8", 8), ("32 adapters, 8 places on the card", "on8", 32)]
    F["lo_rows"] = "".join(f"<tr><td>{n}</td>" + td(f"{tok(t, k):,.0f}", f"{100 * tok(t, k) / b:.0f}%") + "</tr>" for n, t, k in rows)
    need(tok("on8", 8) > .8 * tok("on8", 1) and tok("on8", 32) < tok("on8", 8), "mixing 8 costs little more than 1; more than fit costs more")
    tp1 = lambda k: med([x["tpot_p50"] for x in R["on8"][f"u1_k{k}"]]); run32 = tok("on8", 32) * med([x["tpot_p50"] for x in R["on8"]["u64_k32"]]) / 1000   # Little: requests decoding = tokens a second x time per token
    F["lo_reading"] = (f"Using an adapter at all costs about {100 - 100 * tok('on8', 1) / b:.0f}%, far more than its 0.13% of extra reading. Even one user alone goes from {tp1(0):.1f} to {tp1(1):.1f} ms a step: likely the extra small operations started in every layer (we did not trace it). Mixing eight in one step costs hardly more than one: {100 * tok('on8', 8) / tok('on8', 1):.0f}% of its speed. "
        f"With 32 in use and places for 8, the speed falls to {100 * tok('on8', 32) / b:.0f}%: a place stays taken while any answer with that adapter is being written, so with 2 users for each adapter only 8 × 2 = 16 of the 64 run at a time (check: {tok('on8', 32):,.0f} tokens a second × {med([x['tpot_p50'] for x in R['on8']['u64_k32']]):.1f} ms a token = {run32:.0f}) and the others queue for whole answers, not for the 20 MB to move (typical first token {ms(med([x['ttft_p50'] for x in R['on8']['u64_k32']]))} against {ms(med([x['ttft_p50'] for x in R['on8']['u64_k8']]))}).")
    if X := run("lora_check"):
        need(X["pairs_that_differ_on_some_prompt"] == X["pairs"], "every two adapters answer differently on some prompt")

if BAD:
    raise SystemExit("PAGE AND DATA DISAGREE: " + "; ".join(BAD))
os.makedirs(os.path.join(SRC, "out"), exist_ok=True)
json.dump({"fill": F}, open(os.path.join(SRC, "out", "l12.json"), "w"), indent=0)
open(os.path.join(SRC, "parts", "22_js_l12_data.js"), "w").write("// written by code/fl_numbers.py\nwindow.L12=" + json.dumps(D) + ";\n")
print(len(F), "keys; runs missing:", [n for n in ("route", "util", "stop", "cold", "ramp", "lora") if not run(n)])
