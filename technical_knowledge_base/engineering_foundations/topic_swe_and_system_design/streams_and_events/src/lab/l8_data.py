"""Write the page's data (parts/22_js_l8_data.js, window.L8) and the prose tokens (out/l8.json) from this page's runs.

Reads src/runs/l8_{dual,outbox,cost,order,replay,keys,group,join,saga}.json (made by l8_runs.py) and the course world's
runs/kafka.json. Every number a tab prints from a run is a token @NAME@ filled from here by build.sh. A table of crash
counts shows one whole repeat, the one with the median crash count; a name ending in 3 gives the three repeats' values."""
import json
import os
import statistics as st

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..")
WORLD = os.path.join(SRC, "..", "..", "src", "world", "runs", "kafka.json")


def load(n):
    return json.load(open(os.path.join(SRC, "runs", f"l8_{n}.json")))["runs"]


n0 = lambda x: f"{round(x):,}"
f1 = lambda x: f"{x:.1f}"
f2 = lambda x: f"{x:.2f}"
med = st.median


def three(xs, f=n0):
    a, b, c = [f(x) for x in xs]
    return f"{a}, {b} and {c}"


def mid(rs, key):
    return sorted(rs, key=key)[1]


T, D = {}, {}
# 1. the dual write
for design, p in (("commit_first", "CF"), ("publish_first", "PF")):
    rs = [r for r in load("dual") if r["design"] == design]
    m = mid(rs, lambda r: r["crashes"])
    for k, t in (("crashes", "CRASH"), ("stored", "STORED"), ("events", "EVENTS"), ("lost", "LOST"), ("phantom", "PHANTOM")):
        T[f"{p}_{t}"] = n0(m[k])
        T[f"{p}_{t}3"] = three([r[k] for r in rs])
# 2. the replay
rs = load("replay")
for g, p in (("usage", "U"), ("search", "S")):
    T[f"RP_{p}_N"] = n0(med([r[g]["read"] for r in rs]))
    T[f"RP_{p}_S"] = f1(med([r[g]["s"] for r in rs]))
    T[f"RP_{p}_LEFT"] = n0(med([r[g]["in_topic_after"] for r in rs]))
    assert all(r[g]["read"] == r[g]["in_topic_after"] == 200_000 for r in rs)
# 3. keys
rs = load("keys")
r = rs[0]
name = lambda u, n: f"{u}{'abcd'[n - 1]}"
got = [(p, o, name(u, n), i) for p, o, u, n, i in r["read_partition_offset_user_nth_sentindex"]]
T["KEY_SENT"] = " ".join(x[2] for x in sorted(got, key=lambda x: x[3]))
T["KEY_READ"] = " ".join(x[2] for x in got)
for p in range(3):
    T[f"KEY_P{p}"] = " ".join(x[2] for x in sorted(got, key=lambda x: x[1]) if x[0] == p)
parts = lambda r: sorted((x[0], x[1], x[2], x[3]) for x in r["read_partition_offset_user_nth_sentindex"])
assert all(parts(x) == parts(r) for x in rs), "the partitions differ between repeats"


def murmur2(s):
    d, m, M = s.encode(), 0x5BD1E995, 0xFFFFFFFF
    h = (0x9747B28C ^ len(d)) & M
    for i in range(0, len(d) // 4 * 4, 4):
        k = int.from_bytes(d[i:i + 4], "little") * m & M
        k = (k ^ k >> 24) * m & M
        h = h * m & M ^ k
    t = d[len(d) // 4 * 4:]
    if t:
        h = (h ^ int.from_bytes(t, "little")) * m & M
    h = (h ^ h >> 13) * m & M
    return (h ^ h >> 15) & 0x7FFFFFFF


for x in got:
    assert murmur2(x[2][:-1]) % 3 == x[0], x
T["H4"] = n0(murmur2("4"))
T["H4M3"] = str(murmur2("4") % 3)
mv = [u for u in "1247" if murmur2(u) % 3 != murmur2(u) % 4]
st_ = [u for u in "1247" if u not in mv]
T["MOVED"] = (f"users {', '.join(mv[:-1])} and {mv[-1]} move, and only user {st_[0]} stays" if len(st_) == 1 else str(mv))
w = json.load(open(WORLD))["summary"]
T["LEAD_GAP"] = f1(w["leader_partition0_gap_s"]["median"])
for v, p in (("eager", "E"), ("cooperative", "C"), ("static", "S"), ("static_restart", "R"), ("consumer_protocol", "N")):
    T[f"W{p}_DUP"] = n0(w[f"{v}_duplicates"]["median"])
    T[f"W{p}_WD"] = f1(w[f"{v}_worst_delay_s"]["median"])
    T[f"W{p}_REV"] = f"{n0(w[f'{v}_revoked_c2_join']['median'])}, {n0(w[f'{v}_revoked_c3_join']['median'])}"
T["ACKALL"] = n0(round(w["produce_acks_all_msgs_s"]["median"], -3))
T["ACK1"] = n0(round(w["produce_acks_1_msgs_s"]["median"], -3))
# 4. the consumer group
rs = load("group")
D["gap"] = {}
for v, p in (("killed", "GK"), ("killed_10s", "GT"), ("killed_static_back_5s", "GS"), ("stopped", "GC")):
    g = [r for r in rs if r["variant"] == v]
    T[f"{p}_GAP"], T[f"{p}_GAP3"] = f1(med([r["gap_s"] for r in g])), three([r["gap_s"] for r in g], f1)
    T[f"{p}_DUP"], T[f"{p}_DUP3"] = n0(med([r["duplicates"] for r in g])), three([r["duplicates"] for r in g])
    T[f"{p}_LATE"] = n0(round(med([r["events_late_over_1s"] for r in g]), -2))
    assert all(r["missing"] == 0 for r in g)
    m = mid(g, lambda r: r["gap_s"])
    if v in ("killed", "stopped"):
        d = m["delay_by_second"]
        D["gap"][v] = d["dead"]
        T[f"{p}_WORST"] = f1(m["worst_delay_s"]) if v == "killed" else f2(m["worst_delay_s"])
        T.setdefault("OTH_WORST", 0)
        T["OTH_WORST"] = max(float(T["OTH_WORST"]), m["worst_delay_others_s"])
T["OTH_WORST"] = f1(T["OTH_WORST"])
rs = load("join")
for v, p in ((False, "JN"), (True, "JY")):
    g = [r for r in rs if r["saves_before_giving_up"] is v]
    T[f"{p}_DUP3"] = three([r["duplicates"] for r in g])
    T[f"{p}_WD"] = f1(med([r["worst_delay_s"] for r in g]))
    assert all(r["missing"] == 0 for r in g)
# 5. the outbox
for b, p in ((10, "OB"), (1, "O1")):
    rs = [r for r in load("outbox") if r["batch"] == b]
    m = mid(rs, lambda r: r["relay_crashes"])
    T[f"{p}_SC"], T[f"{p}_RC"] = n0(m["sender_crashes"]), n0(m["relay_crashes"])
    T[f"{p}_UC"] = n0(m["usage_crashes_inside"] + m["usage_crashes_before_offset"])
    for k, t in (("stored", "STORED"), ("events", "EV"), ("lost", "LOST"), ("phantom", "PH"), ("duplicates", "DUP"),
                 ("counted", "COUNT"), ("counted_without_check", "NOCHK"), ("users_wrong_without_check", "WRONG")):
        T[f"{p}_{t}"] = n0(m[k])
        T[f"{p}_{t}3"] = three([r[k] for r in rs])
    T[f"{p}_RC3"] = three([r["relay_crashes"] for r in rs])
    T[f"{p}_REREAD"] = n0(m["counted_without_check"] - m["events"])   # read again by the usage service after its own crashes
    assert all(r["lost"] == r["phantom"] == 0 and r["counted"] == 1000 and r["users_right"] == r["users"] for r in rs)
rs = load("cost")
for k, t in (("message_only_ms", "MSG"), ("outbox_ms", "OUT"), ("commit_first_ms", "PUB")):
    T[f"C_{t}"] = f2(med([r[k]["p50"] for r in rs]))
    T[f"C_{t}99"] = f2(med([r[k]["p99"] for r in rs]))
T["C_D50"], T["C_D99"] = n0(med([r["delay_ms"]["p50"] for r in rs])), n0(med([r["delay_ms"]["p99"] for r in rs]))
T["C_E50"] = f1(med([r["delay_save_each_ms"]["p50"] for r in rs]) / 1000)
T["C_RELAY"] = n0(round(med([r["relay_events_s"] for r in rs]), -2))
rs = load("order")
T["OR_W3"] = three([r["out_of_order_within_a_user"] for r in rs if not r["skip_locked"]])
if len(set(T["OR_W3"].replace(" and ", ", ").split(", "))) == 1:
    T["OR_W3"] = T["OR_W3"].split(",")[0]
T["OR_S3"] = three([r["out_of_order_within_a_user"] for r in rs if r["skip_locked"]])
# 6. the saga
for h, p in (("inline", "SI"), ("saga", "SS")):
    rs = [r for r in load("saga") if r["how"] == h]
    m = mid(rs, lambda r: r["crashes"])
    for k, t in (("crashes", "CR"), ("complete", "OK"), ("refunded", "REF"), ("paid_not_upgraded", "BAD"),
                 ("upgraded_no_receipt", "NOR"), ("pauses", "PA"), ("lost_claims", "LC")):
        T[f"{p}_{t}"] = n0(m[k])
        T[f"{p}_{t}3"] = three([r[k] for r in rs])
    # every upgrade is in exactly one row of the table
    assert all(r["complete"] + r["refunded"] + r["paid_not_upgraded"] + r["upgraded_no_receipt"] == 1000 for r in rs), h
    if h == "saga":
        assert all((r["complete"], r["refunded"]) == (900, 100) for r in rs)

os.makedirs(os.path.join(SRC, "out"), exist_ok=True)
json.dump({"tokens": T, "data": D}, open(os.path.join(SRC, "out", "l8.json"), "w"), indent=1)
open(os.path.join(SRC, "parts", "22_js_l8_data.js"), "w").write(
    "// written by src/lab/l8_data.py from src/runs/l8_*.json; do not edit by hand\nwindow.L8=" + json.dumps(D, separators=(",", ":")) + ";\n")
print(len(T), "tokens")
