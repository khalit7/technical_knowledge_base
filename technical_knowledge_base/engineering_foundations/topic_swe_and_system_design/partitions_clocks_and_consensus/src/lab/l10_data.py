"""Fill the page's prose tokens (out/l10.json) and the figures' data (parts/22_js_l10_data.js, window.L10) from src/runs/ and the
course world's runs/etcd.json. Every number a tab prints from a run is a token @NAME@ filled from here by build.sh."""
import html, json, os, re
import statistics as st

H = os.path.dirname(os.path.abspath(__file__)); S = H + "/.."
W = S + "/../../src/world/runs/etcd.json"
load = lambda n: json.load(open(f"{S}/runs/l10_{n}.json"))
f1, f2, n0 = (lambda x: f"{x:.1f}"), (lambda x: f"{x:.2f}"), (lambda x: f"{round(x):,}")
three = lambda xs, f: "{}, {} and {}".format(*map(f, xs))
T = {}


def part(name):   # a run that is not there yet leaves its tokens unfilled, and build.sh names them
    def deco(f):
        try: f()
        except FileNotFoundError as e: print("missing", name, e)
    return deco


@part("world run h")
def _():
    d = json.load(open(W)); r = d["repeats"] if "repeats" in d else d["results"]
    globals()["HW"] = r


@part("calc")
def _():
    c = load("calc"); u = [f"user {i}" for i in range(1, 9)]; a, b = c["mod"]["mod3"], c["mod"]["mod4"]
    T["MOD_HEAD"] = "".join(f'<th class="n">{i}</th>' for i in range(1, 9))
    T["MOD_3"] = "".join(f'<td class="n">{a[x]}</td>' for x in u)
    T["MOD_4"] = "".join(f'<td class="n">{"<b>%d</b>" % b[x] if a[x] != b[x] else b[x]}</td>' for x in u)
    T["MOD_N"] = str(len(c["mod"]["moved"])); T["MOD_100K"] = n0(c["mod_share_100k"] * 100)
    T["EN_N"] = str(c["interleavings"]["plain"]["orders"]); T["EN_BAD"] = str(c["interleavings"]["plain"]["bad"])
    assert c["interleavings"]["fenced"] == {"orders": c["interleavings"]["plain"]["orders"], "bad": 0}


@part("ring")
def _():
    r = load("ring"); T["RW_MOD"] = f1(r["mod_4"]["moved"] / 100); T["RW_RING"] = f1(r["ring_4_64"]["moved"] / 100)
    T["RW_IMB1"] = f2(r["ring_4_1"]["imb"]); T["RW_IMB64"] = f2(r["ring_4_64"]["imb"])


@part("clock")
def _():
    c = load("clock"); T["CK_PPM"] = n0(abs(c["drift_ppm"])); T["CK_DAY"] = f1(c["drift_s_per_day"]); T["CK_OFF"] = f1(abs(float(c["offset"].replace("ms", ""))))
    assert c["offset"].endswith("ms")


@part("size")
def _():
    c = load("size"); T["SZ_EX"] = n0(c["bytes_per_exchange"]); T["SZ_GB"] = n0(c["gb_per_day_at_10m"]); T["SZ_TB"] = f1(c["tb_per_year"])
    T["SZ_H"] = f1(c["tb_per_year"] * 1e12 / 500e6 / 3600)


@part("majority")
def _():
    m = load("majority"); L = [k["leader_s"] for k in m["kills"]]; WR = [k["write_s"] for k in m["kills"]]
    T["MJ_MIN"], T["MJ_MAX"], T["MJ_MED"] = f1(min(L)), f1(max(L)), f1(st.median(L)); T["MJ_ALL"] = ", ".join(map(f2, L))
    T["MJ_WMED"], T["MJ_WMIN"], T["MJ_WMAX"] = f1(st.median(WR)), f1(min(WR)), f1(max(WR))
    for k, t in (("three_nodes_two_killed", "MJ_32"), ("two_nodes_one_killed", "MJ_21")):
        assert m[k]["accepted_after_s"] is None, k
        more = load("stopped")[k]; assert len(more) == 3 and all(r["accepted_after_s"] is None and r["writes_again_after_restart"] for r in more), k
        T[t] = "None in 10 s"


@part("cost")
def _():
    c = load("cost")
    for k, t in (("put", "PUT"), ("read_majority", "RM"), ("read_local", "RL")):
        T["CO_" + t] = f2(c["p50_ms"][k]); T["CO_" + t + "3"] = ", ".join(f2(r[k]["p50"]) for r in c["repeats"])


@part("fence")
def _():
    d = load("fence"); p, f = d["plain"], d["fenced"]; assert len(p) == len(f) == 10
    T["FN_SENT"] = "110"; T["FN_P_ACC"] = str(sum(r["home_end"] == 2 for r in p)); T["FN_F_REF"] = str(sum(r["home_end"] == 3 for r in f))
    for x, t in ((p, "FN_P_SEEN"), (f, "FN_F_SEEN")):
        s = {r["messages_seen"] for r in x}; assert len(s) == 1, s; T[t] = f"{s.pop()} of 110"
    T["FN_SEEN"] = T["FN_P_SEEN"].split()[0]
    w = [r["lock_passed_after_s"] for r in p + f]; T["FN_PASS"] = f1(st.median(w)); T["FN_PASSMIN"], T["FN_PASSMAX"] = f1(min(w)), f1(max(w))
    tok = [e["token"] for e in f[0]["events"] if e["ev"] == "lock"]; assert tok[0] < tok[1]; T["FN_TOKA"], T["FN_TOKB"] = map(str, tok)


@part("delete")
def _():
    d = load("delete"); m, k = d["map_checks"], d["machines_check"]; assert len(m) == len(k) == 10
    one = lambda x: (lambda s: (len(s) == 1 or 1 / 0) and f"{s.pop()} of 110")({r["messages_seen"] for r in x})
    T["DL_MAP"], T["DL_MACH"] = one(m), one(k); T["DL_MAPN"] = str(sum(r["messages_seen"] == 0 for r in m))
    T["DL_REF"] = str(sum(any(e["ev"] == "delete_refused" and e["who"] == "coordinator 1" for e in r["events"]) for r in k))
    assert all(r["home_end"] == 1 for r in m + k) and T["DL_MACH"] == "110 of 110"


@part("orders")
def _():
    o = load("orders"); T["OD_N"] = n0(o["map_5"]["coordinator_2_to_1"]["orders"]); T["OD_LN"] = n0(o["later_6"]["coordinator_2_to_1"]["orders"])
    for k, t in (("map_5", "MAP"), ("later_6", "LAT"), ("machines_5", "MAC"), ("machines_no_rule", "NOR")):
        for i in (1, 2, 3): T[f"OD_{t}{i}"] = str(o[k][f"coordinator_2_to_{i}"]["bad"])
    c3 = o["three_coordinators"]; T["OD_ST"], T["OD_STB"] = n0(c3["states"]), "none" if c3["bad"] == 0 else 1 / 0


@part("restart")
def _():
    r = load("restart")["same_job"]; assert len(r) == 10 and all(x["home_end"] == 2 for x in r) and not any("delete" in e["ev"] for x in r for e in x["events"])
    T["RS_STOP"] = str(sum(any(e["ev"] == "already_there" and e["who"] == "coordinator 2" for e in x["events"]) for x in r))
    s = {x["messages_seen"] for x in r}; assert s == {110}; T["RS_SEEN"] = "110 of 110"


# the printed programs
src = open(H + "/l10_printed.py").read(); code = open(H + "/l10_code.py").read()
sec = lambda n: re.search(rf"# --- section {n}\n(.*?)(?=\n# --- section|\Z)", src, re.S)[1].strip()
fn = lambda n: re.search(rf"async def {n}\(.*?(?=\n\n\n|\Z)", code, re.S)[0]
for t, c in (("RING", sec(2)), ("LAMPORT", sec(4)), ("VECTOR", sec(5)), ("VOTE", sec(8)), ("FENCE", "\n\n".join(map(fn, ("take_office", "set_home", "newest_here", "drop_copy")))), ("LOCK", fn("renew") + "\n\n" + fn("take_lock"))):
    T["CODE_" + t] = html.escape(c, quote=False)
try:
    K = [r["kill"] for r in HW]; P = [r["partition"]["majority"] for r in HW]
    g = lambda d, *ks: next(d[k] for k in ks if k in d)
    T["H_KILL3"] = three([g(x, "new_leader_s", "leader_s") for x in K], f2); pl = [g(x, "new_leader_s", "leader_s") for x in P]
    T["H_PART3"] = three(pl, f2); T["PT_LEAD"] = f1(st.median(pl)); T["H_HEAL"] = f1(max(r["partition"]["healed_healthy_after_s"] for r in HW))
    for r in HW:
        q = r["partition"]; assert not q["minority_write"]["ok"] and not q["minority_linearizable_read"]["ok"] and q["minority_serializable_read"]["value"] == "v1" and q["healed_read"]["value"] == "from-majority"
except Exception as e: print("world run h:", repr(e))
os.makedirs(S + "/out", exist_ok=True); json.dump({"tokens": T}, open(S + "/out/l10.json", "w"), indent=1)
C = load("calc");
open(S + "/parts/22_js_l10_data.js", "w").write("// written by src/lab/l10_data.py from src/runs/l10_calc.json\nwindow.L10=" + json.dumps({k: C[k] for k in ("ring", "mod", "lamport", "vector", "skew")}) + ";\n")
print(len(T), "tokens")
