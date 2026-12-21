"""Round 5 recomputation for lesson 1 (read-only on the page's run files)."""
import json, statistics as st
O = "~/tech_knowledge_base/technical_knowledge_base/engineering_foundations/topic_swe_and_system_design/building_a_backend_api/src/lab/out/"
L = lambda f: json.load(open(O + f))
t = L("thrcap.json")["closed"]
for k in ("threads@40", "threads@200", "async@200"):
    rps, p50 = t[k]["rps"]["median"], t[k]["p50"]["median"]
    users = int(k.split("@")[1])
    print(k, rps, "p50", p50, "Little W=N/X ms", round(users / rps * 1000, 1))
p = L("probe.json")["variants"]["async"]["repeats"]
print("probe async", [(r["load"]["sent"], r["load"]["span_s"], round(r["load"]["sent"] / r["load"]["span_s"], 2)) for r in p])
c = L("conc.json")["variants"]["async@600"]["repeats"]
print("conc async@600", [(r["sent"], r["ok"], round(r["sent"] / r["span_s"], 1), round(r["sent"] / 10, 1)) for r in c])
h = L("conc_call_threads_call_async.json")["variants"]["call_async@600"]["agg"]
print("httpx async", h["throughput_rps"], "in system ~", round(h["throughput_rps"]["median"] * h["p50"]["median"] / 1000))
print("threads p99", L("cpu.json")["variants"]["threads_1proc"]["agg"]["p99"])
print("shutdown new msg", {k: v["repeats"][0]["new_request"].get("error", v["repeats"][0]["new_request"].get("status")) for k, v in L("shutdown.json")["variants"].items()})
