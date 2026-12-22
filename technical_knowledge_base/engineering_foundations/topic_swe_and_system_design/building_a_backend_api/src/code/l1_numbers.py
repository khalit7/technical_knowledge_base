"""Every number lesson 1 prints, from this lesson's runs (src/lab/out/*.json) and the course world's numbers.json.
Writes out/l1.json ({"tokens": {KEY: text}}, filled into the page as @KEY@ by build.sh) and parts/22_js_api_data.js
(window.API, the figures' data). One canonical value per quantity: the median of the repeats unless said otherwise.
Run by build.sh; standard library only. Rounding with Decimal half-up, so a rebuild prints the same digits."""
import html
import json
import os
from decimal import ROUND_HALF_UP, Decimal

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
LAB = os.path.join(SRC, "lab", "out")
WORLD = os.path.join(SRC, "..", "..", "src", "world")


def load(name):
    p = os.path.join(LAB, name + ".json")
    return json.load(open(p)) if os.path.exists(p) else None


def r(x, d=0):
    q = Decimal(1).scaleb(-d) if d else Decimal(1)
    v = Decimal(str(x)).quantize(q, rounding=ROUND_HALF_UP)
    s = f"{v:,}" if d == 0 else f"{v:,.{d}f}"
    return s


T = {}
num = json.load(open(os.path.join(WORLD, "numbers.json")))
wv = lambda k: num[k]["value"]
T["W_READ"] = r(wv("request.split_total_p50_ms"), 2)
T["W_FIRST"] = r(wv("request.send_first_token_p50_ms"), 1)
T["W_TOTAL_S"] = r(wv("request.send_total_p50_ms") / 1000, 2)
T["V1_LINES"] = str(len(open(os.path.join(WORLD, "app", "v1_memory", "app.py")).read().splitlines()))
T["MSG40"] = r(40 / (wv("request.send_total_p50_ms") / 1000), 0)

conc = load("conc")
V = conc["variants"]
med = lambda key, m: V[key]["agg"][m]["median"]
spread = lambda key, m: V[key]["agg"][m]["spread"]


def tput(key):
    """Requests finished per second: answers / time until the last answer (median of repeats)."""
    return med(key, "throughput_rps")


for tag, key in [("OAT50", "one_at_a_time@50"), ("THR50", "threads@50"), ("THR600", "threads@600"), ("ASY50", "async@50"),
                 ("ASY600", "async@600"), ("BLK50", "async_blocking@50"), ("OFF50", "async_offload@50"),
                 ("OFF600", "async_offload@600"), ("W4OAT", "workers4_one_at_a_time@50"), ("W4ASY600", "workers4_async@600"),
                 ("CALLTHR600", "call_threads@600"), ("CALLASY600", "call_async@600")]:
    T[tag + "_TPUT"] = r(tput(key), 1) if tput(key) < 100 else r(tput(key), 0)
    T[tag + "_P50"] = r(med(key, "p50"), 1)
    T[tag + "_P99"] = r(med(key, "p99"), 1)
    T[tag + "_P50S"] = r(med(key, "p50") / 1000, 1)
    T[tag + "_P99S"] = r(med(key, "p99") / 1000, 1)

cpu = load("cpu")
C = cpu["variants"]
cm = lambda k, m: C[k]["agg"][m]["median"]
alone = cm("async_1proc", "alone_p50")
T["CPU_ALONE"] = r(alone, 1)
T["CPU_ALONE_S"] = r(alone / 1000, 5)
T["CPU_RULE1"] = r(1000 / alone, 0)
for tag, k in [("ASY", "async_1proc"), ("THR", "threads_1proc"), ("W4", "workers4"), ("W4C1", "workers4_one_core")]:
    T[f"CPU_{tag}_RPS"] = r(cm(k, "rps"), 0)
    T[f"CPU_{tag}_P50"] = r(cm(k, "p50"), 0)
    T[f"CPU_{tag}_P99"] = r(cm(k, "p99"), 0)
tp = sorted(x["loaded"]["latency_ms"]["p99"] for x in C["threads_1proc"]["repeats"])
T["CPU_THR_P99_RANGE"] = r(tp[0], 0) + " to " + r(tp[-1], 0)
T["CPU_ASY_LITTLE"] = r(32 / cm("async_1proc", "rps") * 1000, 0)   # Little's law: 32 users in the system / rate
if "workers4_nagle" in C:   # review round 1: the same four workers without TCP_NODELAY
    T["CPU_W4N_RPS"] = r(cm("workers4_nagle", "rps"), 0)
    T["CPU_W4N_P50"] = r(cm("workers4_nagle", "p50"), 1)
    T["CPU_W4N_ALONE"] = r(cm("workers4_nagle", "alone_p50"), 1)
    T["CPU_W4N_X"] = r(cm("workers4_nagle", "rps") / cm("async_1proc", "rps"), 1)
    T["CPU_W4N_SPLIT"] = ", ".join(r(x) for x in C["workers4_nagle"]["repeats"][0]["loaded"]["per_worker"])
T["CPU_W4_X"] = r(cm("workers4", "rps") / cm("async_1proc", "rps"), 1)
pw = C["workers4"]["repeats"]
rat = sorted(max(x["loaded"]["per_worker"]) / min(x["loaded"]["per_worker"]) for x in C["workers4"]["repeats"])
T["CPU_W4_RATIOS"] = r(rat[0], 1) + " to " + r(rat[-1], 1)
T["CPU_W4_SPLIT"] = ", ".join(r(x) for x in pw[0]["loaded"]["per_worker"])
w4r = V["workers4_one_at_a_time@50"]["repeats"][0]
T["W4OAT_BUSY"], T["W4OAT_N"] = str(max(w4r["per_worker"])), str(sum(w4r["per_worker"]))
T["W4OAT_BUSY_S"], T["W4OAT_SPAN"] = r(max(w4r["per_worker"]) / 10, 1), r(w4r["span_s"], 1)
T["W4OAT_R1TPUT"] = r(w4r["throughput_rps"], 1)
T["W4ASYN50_P99"] = r(med("workers4_async_nagle@50", "p99"), 0)
T["W4ASY50_P99"] = r(med("workers4_async@50", "p99"), 0)
T["W4OAT_SPLIT"] = ", ".join(r(x) for x in V["workers4_one_at_a_time@50"]["repeats"][0]["per_worker"])

API = {"conc": {k: V[key]["repeats"][0]["first"][:10] for k, key in
                [("oat", "one_at_a_time@50"), ("thr", "threads@50"), ("asy", "async@50")]},
       "cpu": [{"name": n, "rps": cm(k, "rps")} for n, k in
               [("event loop, 1 process", "async_1proc"), ("40 threads, 1 process", "threads_1proc"),
                ("4 workers, 4 cores", "workers4"), ("4 workers, 1 core", "workers4_one_core")]],
       "cpu_rule": 1000 / alone}

F = V["one_at_a_time@50"]["repeats"][0]["first"]
T["C_OAT_S1"], T["C_OAT_E1"] = r(F[0]["start"], 0), r(F[0]["end"], 0)
T["C_OAT_A2"], T["C_OAT_S2"] = r(F[1]["sched"], 0), r(F[1]["start"], 0)
T["C_OAT_A10"], T["C_OAT_E10"] = r(F[9]["sched"], 0), r(F[9]["end"], 0)

ng = load("nagle")   # review round 1: one near-empty request at a time, with and without TCP_NODELAY
if ng:
    G = ng["variants"]
    for tag, k in [("1P", "one_process"), ("W2", "workers2"), ("W2ND", "workers2_nodelay"), ("W4", "workers4"), ("W4ND", "workers4_nodelay")]:
        T["NG_" + tag] = r(G[k]["p50"]["median"], 2) if G[k]["p50"]["median"] < 10 else r(G[k]["p50"]["median"], 1)

for part in ("thrcap", "probe", "stubdirect", "stream", "shutdown", "container", "capture"):
    d = load(part)
    if d is None:
        continue
    if part == "thrcap":
        cl = d["closed"]
        T["THR_CLOSED200"] = r(cl["threads@200"]["rps"]["median"], 0)
        T["THR_CLOSED200_P50"] = r(cl["threads@200"]["p50"]["median"], 0)
        T["ASY_CLOSED200"] = r(cl["async@200"]["rps"]["median"], 0)
        T["THR_CLOSED200_EX"] = r(cl["threads@200"]["rps"]["median"], 1)
        T["ASY_CLOSED200_P50"] = r(cl["async@200"]["p50"]["median"], 1)
        T["THR_CLOSED200_LITTLE"] = r(200 / cl["threads@200"]["rps"]["median"] * 1000, 1)
        T["THR600_SPREAD"] = r(spread("threads@600", "throughput_rps") * 100, 0) + "%"
        rep0 = V["threads@600"]["repeats"][0]
        T["THR600_SPAN"] = r(rep0["span_s"], 1)
        T["THR600_SENT"] = r(rep0["sent"], 0)
        r0 = json.load(open(os.path.join(LAB, "conc_r0_nofile1024.json")))["variants"]
        T["THR600_R0"] = r(r0["threads@600"]["agg"]["throughput_rps"]["median"], 0)
        T["OFF600_R0"] = r(r0["async_offload@600"]["agg"]["throughput_rps"]["median"], 0)
        T["CALLASY600_R0"] = r(r0["call_async@600"]["agg"]["throughput_rps"]["median"], 0)
        T["CALLTHR600_R0"] = r(r0["call_threads@600"]["agg"]["throughput_rps"]["median"], 0)
        T["THR600_WHYTAG"] = "(a fault in the first runs, found in review)"
        T["THR600_WHY"] = ("<p>The first runs of this lesson gave a different answer: at 600 a second the threads server finished only " +
            T["THR600_R0"] + " a second, about half the rule's 400. The cause was Docker's setting, not the threads. Every open connection is an "
            "open file to the operating system, and a process may hold only so many: its <b>open-file limit</b> (<code>ulimit -n</code>), which "
            "Docker set to 1,024 for the server, against 1,048,576 on the host. At 600 a second the line of waiting requests is thousands of open "
            "connections; past 1,024 the next one cannot be accepted (&ldquo;Too many open files&rdquo;). Python's asyncio then logs the error with "
            "its traceback and means to stop accepting for one second, but it does not stop: the other accepts of the same round fail too, and each "
            "logs an error and sets its own one-second timer (CPython issue 151615, corrected for Python 3.16 only; the app runs Python 3.12; lesson 11, "
            "section 1, measures about 19,000 failed tries a second on the course's app). So the server spends its turns failing to accept, and takes in work in bursts. The course's expert review measured it outside Docker: the same server finished 391 to 394 a second, and 253 a second with "
            "the limit set to 1,024, logging 537,167 &ldquo;Too many open files&rdquo; errors. The runs of sections 2 to 5 (<code>conc</code>, <code>cpu</code>, "
            "<code>thrcap</code>, <code>nagle</code>) were repeated with the limit raised to 65,536 (<code>ulimits</code> in the lab's compose file), and the threads server finished " + T["THR600_TPUT"] + " a second, as the rule says. "
            "Two lessons for production: check a server's open-file limit, since every connection, and every connection it makes onward, uses one; and "
            "a server offered more than it can hold should refuse the excess at once (load shedding, lesson 11) rather than let a line build.</p>")
        o = d["open300"]["threads"]
        T["THRCAP_OPEN_RATE"] = "300"
        T["THR300_TPUT"] = r(o["throughput_rps"]["median"], 0)
        T["THR300_P99"] = r(o["p99"]["median"], 1)
        T["THR_CLOSED40"] = r(d["closed"]["threads@40"]["rps"]["median"], 0)
        T["THR_CLOSED200"] = r(d["closed"]["threads@200"]["rps"]["median"], 0)
        T["ASY_CLOSED200"] = r(d["closed"]["async@200"]["rps"]["median"], 0)
    if part == "probe":
        P = d["variants"]
        for tag, k in [("OAT", "one_at_a_time"), ("BLK", "async_blocking"), ("ASY", "async")]:
            x0 = P[k]["repeats"][0]   # final polish: the table shows repeat 1, the repeat the text and the figure use
            T[f"PR_{tag}_TPUT"] = r(x0["load"]["throughput_rps"], 1)
            T[f"PR_{tag}_H50"] = r(x0["health_ms"]["p50"], 1)
            T[f"PR_{tag}_HMAX"] = r(x0["health_ms"]["max"], 0)
            T[f"PR_{tag}_HMAX_S"] = r(x0["health_ms"]["max"] / 1000, 0)
            T[f"PR_{tag}_H50_ALL"] = ", ".join(r(v, 1) for v in P[k]["health_p50"]["repeats"])
            T[f"PR_{tag}_HMAX_ALL"] = ", ".join(r(v, 0) for v in P[k]["health_max"]["repeats"])
        T["PR_BLK_N"] = str(len(P["async_blocking"]["repeats"][0]["series"]))
        bs = [[x for x in rp["series"] if isinstance(x, (int, float))] for rp in P["async_blocking"]["repeats"]]
        f = lambda v: (r(v / 1000, 1) + " s") if v >= 1000 else (r(v, 0) + " ms" if v >= 10 else r(v, 1) + " ms")
        T["PR_BLK_SERIES"] = ", ".join(f(v) for v in bs[0])
        T["PR_BLK_LAST_MAX"] = f(max(b[-1] for b in bs))
        T["PR_BLK_NS"] = " or ".join(sorted({str(len(b)) for b in bs}))
        T["PR_BLK_H50_REQ"] = r(P["async_blocking"]["health_p50"]["median"] / 100, 0)
        API["probe"] = {tag: [x for x in P[k]["repeats"][0]["series"] if isinstance(x, (int, float))]
                        for tag, k in [("oat", "one_at_a_time"), ("blk", "async_blocking"), ("asy", "async")]}
    if part == "container":
        def size(x):
            x = x.strip()
            for u, f in (("kB", 1e-3), ("MB", 1.0), ("GB", 1e3), ("B", 1e-6)):
                if x.endswith(u):
                    return float(x[:-len(u)]) * f
            return 0.0
        H = [l.split("\t", 1) for l in d["history"]]
        code = sum(size(a) for a, b in H if "COPY" in b and ("v1_memory" in b or "v2_postgres" in b or "chatapp" in b or "stub" in b or "multi:" in b))
        deps = sum(size(a) for a, b in H if "pip install" in b)
        T["L_DEPS"] = r(deps, 1)
        T["L_CODE"] = r(code * 1000, 0)
        hist = json.load(open(os.path.join(LAB, "history.json")))
        HH = hist["history"]
        os_mb = sum(size(a) for a, b in HH if "debian" in b.lower() and "apt-get" not in b)
        py_mb = sum(size(a) for a, b in HH if ("apt-get" in b or "python.tar" in b or "ln -svT" in b))
        T["L_OS"], T["L_PY"] = r(os_mb, 0), r(py_mb, 1)
        T["IMG_SIZE"], T["SLIM_SIZE"] = hist["docker_image_ls_size"].replace("MB", ""), hist["python_slim_image_ls_size"].replace("MB", "")
        # review round 1: with the containerd image store, docker image ls's size is disk usage (unpacked + compressed);
        # the unpacked sizes are the layers of docker history summed (the base: every line below WORKDIR /srv)
        cut = next(i for i, (a, b) in enumerate(HH) if "WORKDIR /srv" in b and "/srv/" not in b)
        T["IMG_UNPACKED"] = r(sum(size(a) for a, b in HH), 0)
        T["SLIM_UNPACKED"] = r(sum(size(a) for a, b in HH[cut:]), 0)
        isz = json.load(open(os.path.join(LAB, "image_size.json")))
        T["IMG_COMP"] = r(isz["app_compressed_bytes"] / 1e6, 1)
        T["L_COPIES"] = str(sum(1 for a, b in H if "COPY" in b and "requirements" not in b and "file:49635" not in b))
        T["C_START"] = r(d["first_answer_ms"]["median"], 0)
        T["C_RUN"] = r(sorted(x["run_returned_ms"] for x in d["starts"])[2], 0)
        T["C_MEM"] = r(float(d["starts"][2]["mem"].split("MiB")[0]), 0)
        API["layers"] = [["Debian", os_mb], ["Python 3.12", py_mb], ["libraries", deps], ["the code", code]]
    if part == "capture":
        rows = []
        for e in d["exchanges"]:
            b = "" if e["body"] is None else (e["body"] if isinstance(e["body"], str) else json.dumps(e["body"]))
            rows.append("<tr><td>" + html.escape(e["label"]) + "</td><td><code>" + e["method"] + " " + html.escape(e["path"]) +
                        (" " + html.escape(b) if b else "") + "</code>" + (" (token)" if e["auth"] else "") + "</td><td class=\"n\">" +
                        str(e["status"]) + "</td><td><code>" + html.escape(e["response"][:220]) + "</code></td></tr>")
        T["CAP_TABLE"] = ('<div class="tw"><table class="dl-t"><tr><th>What</th><th>Request</th><th>Status</th><th>Body of the answer</th></tr>'
                          + "".join(rows) + "</table></div>")
        T["CAP_DATE"] = d["date"][:10]
        T["CAP_STREAM"] = html.escape(d["stream"]["text"]).rstrip("\n")   # real newlines (the box is pre-wrap), so a text export keeps the blank lines
    if part == "stubdirect":
        T["STUB600_TPUT"] = r(d["throughput_rps"]["median"], 0)
        T["STUB600_P99"] = r(d["p99"]["median"], 1)
        ca = V["call_async@600"]["repeats"]
        failed = sum(x["sent"] - x["ok"] for x in ca) / sum(x["sent"] for x in ca)
        T["CALL_FAILED"] = ("about 1 in " + r(1 / failed, 0)) if failed else "none"
        cr = sorted(x["throughput_rps"] for x in ca)
        T["CALLASY600_RANGE"] = r(cr[0], 0) + " to " + r(cr[-1], 0)
        T["CALLTAG"] = "(measured)"
        T["CALLSRC"] = ("runs <code>conc</code> (variants call_threads and call_async: 5 s at 600 a second, 3 repeats) and <code>stubdirect</code>; "
                        "the course world README (httpx against aiohttp under many requests in flight);")
        T["CALL_INFLIGHT"] = r(round(V["call_async@600"]["agg"]["throughput_rps"]["median"] * med("call_async@600", "p50") / 1000, -2), 0)
        T["CALL_WHY"] = ("<p>Setup: the same server, but each request now makes the real call to the model stub, set to answer in 100 ms, "
            "through httpx (the HTTP client the app uses): one shared async client with no limit on its connections (<code>max_connections=None</code>), "
            "or a blocking client per thread. At 600 a second, the threads server finished " + T["CALLTHR600_TPUT"] + " a second; the event loop only " +
            T["CALLASY600_TPUT"] + " (the three repeats gave " + T["CALLASY600_RANGE"] + "), with a p50 of " + T["CALLASY600_P50S"] + " s, so about " +
            T["CALL_INFLIGHT"] + " calls were in flight on average (Little's law: " + T["CALLASY600_TPUT"] + " a second &times; " + T["CALLASY600_P50S"] +
            " s); " + T["CALL_FAILED"] + " of the requests failed. The stub was not the limit: sent the same 600 a second directly, it answered " +
            T["STUB600_TPUT"] + " a second with a p99 of " + T["STUB600_P99"] + " ms. The limit was the client. The likely cause, not profiled here, is "
            "httpx's connection pool (httpcore 1.0.9) going over every connection and every waiting request each time one changes, work that grows "
            "with the number in flight; the course world found the same slowdown (60 concurrent 100 ms requests took 244 ms with httpx against "
            "103 ms with aiohttp), which is why its load generator uses aiohttp. Like with like, outside Docker (the course's expert review): httpx "
            "made 126 a second on this route and aiohttp 583 (p99 103 ms); inside Docker here, httpx made " + T["CALLASY600_TPUT"] + ". For the app: "
            "v3 (the course's complete version of the app) sends its model calls through one shared httpx client with up to 1,000 connections, so before "
            "it takes hundreds of messages a second that client needs a <b>load test</b> (a run at the expected rate, as here), and another client if it "
            "falls short.</p>")
        T["CALL_DETAIL"] = T["CALL_WHY"][3:-4]
    if part == "stream":
        sm, wh = d["stream"], d["whole"]
        T["ST_HEAD"] = r(sm["headers_ms"]["median"], 1)
        T["ST_FIRST"] = r(sm["first_token_ms"]["median"], 1)
        T["ST_DONE"] = r(sm["done_ms"]["median"], 0)
        T["WH_DONE"] = r(wh["done_ms"]["median"], 0)
        T["ST_X"] = r(wh["done_ms"]["median"] / sm["first_token_ms"]["median"], 0)
        T["ST_FIRSTEXTRA"] = r(sm["first_token_ms"]["median"] - 35.1, 1)
        API["stream"] = {"first": sm["first_token_ms"]["median"], "done": sm["done_ms"]["median"], "wdone": wh["done_ms"]["median"]}
    if part == "shutdown":
        SV = d["variants"]
        T["SH_REPEATS"] = str(len(next(iter(SV.values()))["repeats"]))
        def rep(k):
            return SV[k]["repeats"][0]
        def newtxt(x):
            if "status" in x:
                return "an answer, status " + str(x["status"])
            e = x.get("error", "")
            return "Connection refused" if "Refused" in e else ("a reset connection" if "Reset" in e else e)
        def ntok(k):
            toks = sorted((s_.get("tokens") or 0) for s_ in rep(k)["streams"])
            return toks[len(toks) // 2]
        T["SH_G_RET"] = r(rep("graceful")["signal"]["returned_ms"] / 1000, 1)
        T["SH_G_NEW"] = newtxt(rep("graceful")["new_request"])
        T["SH_L_TOK"] = r(ntok("graceful_long_replies"), 0)
        T["SH_D_TOK"] = r(ntok("drain_bounded"), 0)
        T["SH_D_CODE"] = str(rep("drain_bounded")["exit_code"])
        T["SH_D_RET"] = r(rep("drain_bounded")["signal"]["returned_ms"] / 1000, 1)
        T["SH_S_NEW"] = newtxt(rep("shell_wrapper")["new_request"])
        T["SH_K_NEW"] = newtxt(rep("sigkill")["new_request"])
        ei = json.load(open(os.path.join(LAB, "exit_init.json")))["exit_code"]
        T["SH_EXITNOTE"] = ("after its shutdown uvicorn re-raises the signal it caught (<code>signal.raise_signal</code> in its <code>server.py</code>), so behind an init it ends 'killed by SIGTERM', exit " +
                            str(ei["behind_init"]) + " (128 + 15), even after a clean drain; as PID 1 the kernel ignores that re-raised signal and the exit is " + str(ei["uvicorn_pid1"]) +
                            " (both measured, run <code>exit_init</code>). 137 (128 + 9) means SIGKILL. So read a clean stop from the exit code only knowing which process is PID 1.")
        names = [("graceful", "Graceful, short replies (drain bound 30 s, the image's value)"), ("graceful_long_replies", "Graceful, long replies (drain bound 30 s, the image's value)"), ("drain_bounded", "Bounded drain (5 s)"),
                 ("shell_wrapper", "A shell in front"), ("shell_single", "sh -c with one command"), ("sigkill", "SIGKILL at once")]
        rows, shut = [], []
        for k, lab in names:
            if k not in SV:
                continue
            x = rep(k)
            full = sum(1 for s_ in x["streams"] if s_.get("done") or (s_.get("tokens") and not s_.get("error") and s_.get("tokens") >= (256 if "long" not in k and "drain" not in k else 2048)))
            toks = "/".join(str(s_.get("tokens") or 0) for s_ in x["streams"])
            pid1 = "uvicorn" if "uvicorn" in x["pid1"].split()[0] or x["pid1"].startswith("/usr/local/bin/python") else x["pid1"].split()[0]
            rows.append("<tr><td>" + lab + "</td><td>" + pid1 + "</td><td class=\"n\">" + toks + "</td><td>" + html.escape(newtxt(x["new_request"])) +
                        "</td><td class=\"n\">" + r(x["signal"]["returned_ms"] / 1000, 1) + " s</td><td class=\"n\">" + str(x["exit_code"]) + "</td></tr>")
            if k != "shell_single":
                ends = [(s_.get("end_ms") or s_.get("done_ms") or s_.get("at_ms") or 0) for s_ in x["streams"]]
                shut.append({"title": lab, "how": "docker kill" if k == "sigkill" else "docker stop", "signal": x["signal"]["sent_ms"],
                             "exit": x["signal"]["returned_ms"], "code": x["exit_code"], "new_at": 1300, "new_ok": "status" in x["new_request"], "new_label": "answered" if "status" in x["new_request"] else ("reset" if "Reset" in x["new_request"].get("error", "") else "refused"),
                             "new_ms": (x["new_request"].get("at_ms", 1300) - 1300) if "status" in x["new_request"] else 30,
                             "streams": [{"end": e, "tokens": s_.get("tokens") or 0, "full": (s_.get("tokens") or 0) >= (2048 if k in ("graceful_long_replies", "drain_bounded") else 256)} for e, s_ in zip(ends, x["streams"])],
                             "max": max(ends + [x["signal"]["returned_ms"]]) * 1.05,
                             "cap": lab + ": replies received " + toks + " tokens; the new message got " + newtxt(x["new_request"]) +
                                    "; the container was gone " + r(x["signal"]["returned_ms"] / 1000, 1) + " s after the replies started, exit code " + str(x["exit_code"]) + "."})
        T["SH_TABLE"] = ('<div class="tw"><table class="dl-t"><tr><th>Variant</th><th>PID 1</th><th>Tokens each reply received</th><th>The new message at 1.3 s</th>'
                         '<th>Container gone at</th><th>Exit code</th></tr>' + "".join(rows) + "</table></div>")
        API["shut"] = shut

RUNS = [("conc", "the 100 ms handler written each way, at 50 and 600 a second (open loop, 10 s; the real-call variants 5 s)"),
        ("probe", "a health check every 200 ms during three of those runs"), ("thrcap", "threads and the event loop at 300 a second, and held by 40 and 200 steady users"),
        ("stubdirect", "the stub alone at 600 a second"), ("cpu", "about 5 ms of Python per request, 32 steady users, 10 s"),
        ("stream", "v1's streamed reply against the whole reply, 10 messages one at a time"),
        ("shutdown", "six ways to stop v1 with four replies in flight"), ("container", "the image's layers, five starts of v1 timed to the first answer"),
        ("capture", "v1's answers to each kind of request, kept verbatim"),
        ("nagle", "one near-empty request at a time: one process, two and four workers, with and without TCP_NODELAY (review round 1)")]
rows = []
for name, what in RUNS:
    d = load(name)
    if d is None:
        continue
    rows.append("<tr><td><code>" + name + "</code></td><td>" + what + "</td><td>" + html.escape(d.get("date", "")[:16]) + "</td><td class=\"n\">" +
                r((d.get("machine") or {}).get("load_1min", 0), 1) + "</td></tr>")
T["RUNS_TABLE"] = ('<div class="tw"><table class="dl-t"><tr><th>Run</th><th>What</th><th>When</th><th>Machine load before (1 min)</th></tr>' +
                   "".join(rows) + "</table></div>")
sp_rows = []
for key in V:
    a_ = V[key]["agg"]
    sp_rows.append("<tr><td><code>" + key + "</code></td><td class=\"n\">" + r(a_["throughput_rps"]["median"], 1) + "</td><td class=\"n\">" +
                   r(a_["throughput_rps"]["spread"] * 100, 1) + "%</td><td class=\"n\">" + r(a_["p99"]["median"], 1) + "</td><td class=\"n\">" +
                   r(a_["p99"]["spread"] * 100, 1) + "%</td></tr>")
for key in C:
    a_ = C[key]["agg"]
    sp_rows.append("<tr><td><code>cpu " + key + "</code></td><td class=\"n\">" + r(a_["rps"]["median"], 1) + "</td><td class=\"n\">" +
                   r(a_["rps"]["spread"] * 100, 1) + "%</td><td class=\"n\">" + (r(a_["p99"]["median"], 1) if "p99" in a_ else "") + "</td><td class=\"n\">" +
                   (r(a_["p99"]["spread"] * 100, 1) + "%" if "p99" in a_ else "") + "</td></tr>")
T["SPREADS_TABLE"] = ('<div class="tw"><table class="dl-t"><tr><th>Run and variant (rate a second)</th><th>Finished a second, median</th><th>Spread</th>'
                      '<th>p99 ms, median</th><th>Spread</th></tr>' + "".join(sp_rows) + "</table></div>")
T["SHARE_NOTE"] = "the load average before each run is listed below; the client and the servers were pinned to their own cores, which other lessons' stacks also use, taking turns through the lock"

json.dump({"tokens": T}, open(os.path.join(SRC, "out", "l1.json"), "w"), indent=1, sort_keys=True)
open(os.path.join(SRC, "parts", "22_js_api_data.js"), "w").write(
    "// written by src/code/l1_numbers.py from src/lab/out/*.json; do not edit by hand\nwindow.API=" +
    json.dumps(API, separators=(",", ":")) + ";\n")
print(len(T), "tokens")
