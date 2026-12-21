"""Small figure inputs from the raw outputs of l6_runs.py (kept outside the repository in ~/kb_data/swe/l6/), written
into src/runs/ so the page builds without the raw files:
  flame   py-spy's collapsed stacks of the app as it is and of the variant (the middle repeat by sample count of each):
          a tree of frames merged by function and file (line numbers dropped), frames under 0.4% of the samples cut,
          the always-present outer frames (uvicorn's start-up and asyncio's loop) folded into one root; plus the shares
          of named groups (the handler, FastAPI's parameter parsing and response encoding, uvicorn's HTTP work).
          -> runs/l6_flame.json
  co      every read of the middle repeat (by p99) of each reading of run co: due time and latency, thinned for the
          figure (every read slower than 20 ms kept, one in four of the rest), plus counts above thresholds for all
          three repeats. -> runs/l6_co_fig.json
Run after l6_runs.py:  python src/lab6/l6_analyse.py flame co"""
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "runs")
BIG = os.path.expanduser("~/kb_data/swe/l6")


def frames_of(line):
    st, _, n = line.rstrip("\n").rpartition(" ")
    return [re.sub(r":\d+\)$", ")", f) for f in st.split(";")], int(n)


ROOT_END = "_run (asyncio/events.py)"   # everything below this frame is uvicorn starting and asyncio's loop
GROUPS = {
    "handler": ["read_messages (chatapp/main.py)"],
    "encode": ["jsonable_encoder (fastapi/encoders.py)"],
    "serialize": ["serialize_response (fastapi/routing.py)"],
    "params": ["solve_dependencies (fastapi/dependencies/utils.py)"],
    "http_in": ["data_received (uvicorn/protocols/http/h11_impl.py)"],
    "http_out": ["send (uvicorn/protocols/http/h11_impl.py)"],
    "db": ["fetch (asyncpg/pool.py)"],
    "routing_mw": ["__call__ (starlette/routing.py)"],
    "render": ["render (starlette/responses.py)"],
    "resp_init": ["__init__ (starlette/responses.py)"],
}


def tree(path, cut=0.004):
    total = 0
    root = {"n": "all samples", "v": 0, "c": {}}
    incl = {}
    for line in open(path):
        if not line.strip():
            continue
        fr, n = frames_of(line)
        total += n
        if ROOT_END in fr:
            fr = fr[fr.index(ROOT_END) + 1:]
        node = root
        node["v"] += n
        for f in fr:
            node = node["c"].setdefault(f, {"n": f, "v": 0, "c": {}})
            node["v"] += n
        for f in set(fr):
            incl[f] = incl.get(f, 0) + n

    def prune(nd):
        kids = [prune(k) for k in sorted(nd["c"].values(), key=lambda k: -k["v"]) if k["v"] >= cut * total]
        return [nd["n"], nd["v"], kids] if kids else [nd["n"], nd["v"]]
    groups = {g: round(sum(incl.get(f, 0) for f in fs) / total, 4) for g, fs in GROUPS.items()}
    return {"samples": total, "tree": prune(root), "groups": groups}


def middle(paths, key):
    vals = sorted(((key(p), p) for p in paths))
    return vals[len(vals) // 2][1]


def run_flame():
    P = os.path.join(BIG, "prof")
    as_is = [os.path.join(P, f"read_r{i}.txt") for i in range(3)]
    var = [os.path.join(P, f"variant_r{i}.txt") for i in range(3)]
    count = lambda p: sum(frames_of(l)[1] for l in open(p) if l.strip())
    out = {"note": __doc__.split("\n  co ")[0]}
    for name, ps in (("as_is", as_is), ("variant", var)):
        mid = middle(ps, count)
        t = tree(mid)
        t["file"] = os.path.basename(mid)
        t["groups_all_repeats"] = {g: [tree(p)["groups"][g] for p in ps] for g in GROUPS}
        out[name] = t
    s = json.dumps(out, separators=(",", ":"))
    open(os.path.join(OUT, "l6_flame.json"), "w").write(s + "\n")
    print("flame", len(s), "bytes", out["as_is"]["groups"], out["variant"]["groups"])


def run_co():
    co = json.load(open(os.path.join(OUT, "l6_co.json")))
    C = os.path.join(BIG, "co")
    out = {"counts": {}}
    for kind, idx in (("closed", 1), ("open", 2), ("k6vus", 1), ("k6rate", 1)):
        reps = []
        for r in range(3):
            rows = json.load(open(os.path.join(C, f"{kind}_r{r}.json")))
            if kind in ("closed", "open"):
                send = np.array([x[1] for x in rows]); due = np.array([x[2] for x in rows]); t = np.array([x[0] for x in rows])
            else:   # k6 rows: (end time since window start, ms): due time = end - latency
                send = np.array([x[1] for x in rows]); due = send; t = np.array([x[0] - x[1] / 1000 for x in rows])
            reps.append((t, send, due))
        p99 = [float(np.percentile(rep[1], 99)) for rep in reps]
        mid = int(np.argsort(p99)[1])
        cnt = {}
        for basis, j in (("send", 1), ("due", 2)):
            if kind.startswith("k6") and basis == "due":
                continue
            for thr in (100, 500, 1000):
                cnt[f"{basis}_over_{thr}ms"] = [int((rep[j] > thr).sum()) for rep in reps]
            cnt[f"{basis}_n"] = [int(rep[j].size) for rep in reps]
        out["counts"][kind] = cnt
        t, send, due = reps[mid]
        figs = {"send": send} if kind.startswith("k6") else {"send": send, "due": due}
        for basis, arr in figs.items():
            keep = [(round(float(a), 3), round(float(b), 2)) for i, (a, b) in enumerate(zip(t, arr)) if b > 20 or i % 4 == 0]
            out[f"{kind}_{basis}"] = {"repeat": mid, "n": int(arr.size), "p99": round(float(np.percentile(arr, 99)), 1),
                                      "points": keep}
    stalls = co["repeats"][0]["closed"]["stalls"]
    out["stalls_s"] = [s[0] for s in stalls]
    out["stall_ms"] = 1500
    s = json.dumps(out, separators=(",", ":"))
    open(os.path.join(OUT, "l6_co_fig.json"), "w").write(s + "\n")
    print("co fig", len(s), "bytes", json.dumps(out["counts"]))


if __name__ == "__main__":
    for a in sys.argv[1:]:
        {"flame": run_flame, "co": run_co}[a]()
