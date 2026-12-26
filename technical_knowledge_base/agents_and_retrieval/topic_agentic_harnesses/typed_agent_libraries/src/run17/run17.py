"""usage: python3 -B run17.py <port or address of the model server> <most seconds> <seeds, 71-75> <set-up ...>     Tries of the ten practice tasks, all set-ups mixed.
Can be started again: what is done is skipped. Records: ~/kb_data/agents/l17/records/<set-up>/. Exit 3: time was up before all were done."""
import dataclasses, json, os, pathlib, random, shutil, sys, tempfile, threading, time, traceback
from concurrent.futures import ThreadPoolExecutor
HERE = pathlib.Path(__file__).resolve().parent; WORLD = HERE.parents[2] / "src/world"; sys.path[:0] = [str(HERE), str(WORLD)]
import build_tasks as B, finch, libs, runner, sandbox as S
from proxy import Proxy, loose, raw, real
BIG = pathlib.Path(os.environ.get("RECORDS17") or pathlib.Path.home() / "kb_data/agents/l17/records"); TASKS = [t for t in json.loads((WORLD / "out/tasks.json").read_text()) if t["set"] == "practice"]; assert len(TASKS) == 10
port, most, seeds, setups = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4:]; a, _, b = seeds.partition("-"); seeds = range(int(a), int(b or a) + 1); server = port if port.startswith("http") else f"http://127.0.0.1:{port}/v1"
EXTRA = {"chat_template_kwargs": {"enable_thinking": False}}; plain = finch.Settings(model="small", server=server, extra=EXTRA); proxy = Proxy(real(server)); lock = threading.Lock(); t0 = time.time(); bad = []


def one(setup, t, seed):
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="finch_")); start_dir = runner.BIG / "tasks" / t["name"] / "start"; project = S.copy_project(start_dir, tmp); start = time.time(); tools = []
    note = lambda name, args, done: tools.append({"name": name, "args": args, **done})
    try:
        if setup == "plain":
            ev = []; key = f"plain-{t['name']}-{seed}"; address, _ = proxy.new(key, raw(server)); end = finch.work(t["text"], project, dataclasses.replace(plain, seed=seed, server=address), ev.append); proxy.runs.pop(key); end = {"why": end["why"], "reply": end["reply"]}; rec = ev
            m = [(e["tokens_in"], e["tokens_out"], e["tokens_cached"]) for e in ev if e["kind"] == "model"]; tools = [e for e in ev if e["kind"] == "tool"]; wrong = sum("there is no tool" in e["result"] for e in tools)
        else:
            key = f"{setup}-{t['name']}-{seed}"; address, log = proxy.new(key, loose(server) if setup.endswith("_loose") else None, force={"temperature": 0.7, "seed": seed, "max_tokens": 4096, "model": "small", **EXTRA}, drop=("response_format",) if setup == "rep_drop" else ())
            end = libs.SETUPS[setup.removesuffix("_loose")](t["text"], project, address, plain, note); proxy.runs.pop(key)
            ok = [x for x in log if x["status"] == 200]; use = [x["answer"]["usage"] for x in ok]; m = [(u["prompt_tokens"], u["completion_tokens"], (u.get("prompt_tokens_details") or {}).get("cached_tokens") or 0) for u in use]
            names = [c["function"]["name"] for x in ok for c in x["answer"]["choices"][0]["message"].get("tool_calls") or []]; wrong = sum(n not in ("read_file", "edit_file", "run_command", "final_result") for n in names)
            rec = [{"first request": log[0]["request"]}, *[{"answer": x["answer"]["choices"][0] if x["status"] == 200 else x["answer"], "status": x["status"], "new messages": x["request"]["messages"][-3:] if i else None, "tool_choice": x["request"].get("tool_choice")} for i, x in enumerate(log)], {"tools": tools}]
            if end["why"] == "error" and any(x["status"] == 500 for x in log): raise RuntimeError(log[-1]["answer"])
        diff = runner.changes(start_dir, project); score = B.hidden(project, t["name"])
        row = dict(setup=setup, task=t["name"], seed=seed, passed=score["passed"], hidden=score["hidden"], old=score["old"], why=end["why"], reply=end["reply"], refused=end.get("refused", []), calls=len(tools) + (wrong if setup != "plain" else 0), wrong_names=wrong, replies=len(m),
                   first=m[0][0], tokens_in=sum(x[0] for x in m), tokens_out=sum(x[1] for x in m), cached=sum(x[2] for x in m), changed=sorted(diff), seconds=round(time.time() - start, 1))
        (BIG / setup).mkdir(parents=True, exist_ok=True); (BIG / setup / f"{t['name']}_{seed}.json").write_text(json.dumps({"row": row, "diff": diff, "record": rec})); return row
    finally: shutil.rmtree(tmp, ignore_errors=True)


have = {(p.parent.name, *p.stem.rsplit("_", 1)) for p in BIG.glob("*/*_*.json")}; jobs = [(u, t, s) for s in seeds for t in TASKS for u in setups if (u, t["name"], str(s)) not in have]; random.Random(0).shuffle(jobs); left = []
def go(j):
    if time.time() - t0 > most: left.append(j); return
    try: r = one(*j)
    except Exception as e: bad.append(f"{j[0]} {j[1]['name']} {j[2]}: {type(e).__name__}: {str(e)[:300]}"); traceback.print_exc(limit=3); return
    with lock: print(f"{time.time() - t0:5.0f} {r['setup']:10} {r['task']:22} {r['seed']} {'solved' if r['passed'] else '-':6} {r['why']:16} calls {r['calls']:2} wrong {r['wrong_names']} in {r['tokens_in']:7} {r['seconds']:5} s", flush=True)
with ThreadPoolExecutor(22) as ex: list(ex.map(go, jobs))
print(len(jobs) - len(left) - len(bad), "done,", len(left), "left,", len(bad), "failed in", round(time.time() - t0), "s"); [print("FAILED", x) for x in bad]; sys.exit(1 if bad else 3 if left else 0)
