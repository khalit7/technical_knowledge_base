"""Runs the two printed loops on throwaway copies of a task and shows what they do. The server of src/world/serve.sh must run ("small").
usage: python3 -B demo.py <1|2> <task> [seed] [key=value ...]    key: most_calls, most_tokens, most_seconds, test=1 (the person's test for five cents), stop_after=<seconds: Ctrl-C is sent>
Prints each call and the ending, and one JSON line at the end."""
import importlib, json, os, pathlib, signal, sys, tempfile, threading, time
W = pathlib.Path(__file__).resolve().parents[3] / "src/world"; sys.path[:0] = [str(W), str(pathlib.Path(__file__).resolve().parent)]
import finch, sandbox
which, name = sys.argv[1:3]; rest = sys.argv[3:]; seed = int(rest.pop(0)) if rest and "=" not in rest[0] else 21; opt = {k: int(v) for k, v in (x.split("=") for x in rest)}
loop = importlib.import_module(f"loop_{which}"); task = next(t for t in json.loads((W / "out/tasks.json").read_text()) if t["name"] == name)
project = sandbox.copy_project(pathlib.Path.home() / "kb_data/agents/world/tasks" / name / "start"); log = []; t0 = time.time()
if opt.pop("test", 0):
    (project / "tests/test_five.py").write_text('import unittest\nfrom kiosk.money import format_money\n\nclass Five(unittest.TestCase):\n    def test_five(self):\n        self.assertEqual(format_money(5), "0.05")\n'); opt["test"] = ["python3", "-m", "unittest", "tests.test_five"]
real_ask, real_act = loop.ask_model, loop.act
def ask(*a): r = real_ask(*a); log.append({"kind": "model", "at": round(time.time() - t0, 2), **{k: r[k] for k in ("text", "finish", "tokens_in", "tokens_out")}}); return r
def act(n, a, *r): d = real_act(n, a, *r); log.append({"kind": "tool", "at": round(time.time() - t0, 2), "name": n, "args": a, "result": d["result"]}); print(f"  {sum(e['kind'] == 'tool' for e in log):2}  {n:12} {json.dumps(a)[:90]}"); return d
loop.ask_model, loop.act = ask, act
if s := opt.pop("stop_after", 0): threading.Timer(s, lambda: os.kill(os.getpid(), signal.SIGINT)).start()
start = {str(p.relative_to(project)): p.read_text(errors="replace") for p in project.rglob("*") if p.is_file()}
end = loop.work(task["text"], project, finch.Settings(model="small", seed=seed, extra={"chat_template_kwargs": {"enable_thinking": False}}), **opt)
now = {str(p.relative_to(project)): p.read_text(errors="replace") for p in project.rglob("*") if p.is_file()}
print("ENDED BY", end); print(json.dumps({"loop": which, "task": name, "seed": seed, "options": sys.argv[3:], "end": end, "seconds": round(time.time() - t0, 1), "changed": sorted(k for k in now if now[k] != start.get(k)), "log": log}))
