"""smolagents runs programs that the model writes. This executor hands each one to the course's sandbox; no line of it runs outside.
Variables live from step to step as a pickle that is only ever opened inside the sandbox."""
import json
import sandbox
from smolagents.local_python_executor import CodeOutput, PythonExecutor

INSIDE = r'''
import ast, base64, contextlib, io, json, pickle, sys, traceback, types
sys.path.insert(0, "/hands"); import hands
job = json.load(sys.stdin); names = {"__name__": "__main__"}
class Final(BaseException): pass
def final_answer(answer=None): raise Final(answer)
def guard(f):
    def g(*a, **k):
        try: return f(*a, **k)
        except Exception as e: return f"Error: {type(e).__name__}: {e}"
    return g
names.update(final_answer=final_answer, **{k: guard(getattr(hands, k)) for k in ("read_file", "edit_file", "run_command")}); mine = set(names)
for k, v in pickle.loads(base64.b64decode(job["state"])).items() if job["state"] else (): names[k] = pickle.loads(v)
out, back = io.StringIO(), {"error": "", "final": False, "value": ""}
with contextlib.redirect_stdout(out):
    try:
        tree = ast.parse(job["code"]); last = tree.body.pop() if tree.body and isinstance(tree.body[-1], ast.Expr) else None
        exec(compile(tree, "<step>", "exec"), names)
        if last:
            v = eval(compile(ast.Expression(last.value), "<step>", "eval"), names); back["value"] = "" if v is None else str(v)
    except Final as e: back.update(final=True, value=str(e.args[0]))
    except BaseException as e: back["error"] = f"{type(e).__name__}: {e}"
keep = {}
for k, v in names.items():
    if k in mine or k.startswith("__") or isinstance(v, types.ModuleType): continue
    try: keep[k] = pickle.dumps(v)
    except Exception: pass
back.update(out=out.getvalue(), state=base64.b64encode(pickle.dumps(keep)).decode()); print("\n" + json.dumps(back))
'''


class Boxed(PythonExecutor):
    def __init__(self, project, most=20_000, note=lambda *a: None): self.project, self.most, self.note, self.saved = project, most, note, ""
    def send_tools(self, tools): pass           # the three tools stand ready inside the sandbox
    def send_variables(self, variables): pass
    def __call__(self, code):
        done = sandbox.run(["python3", "-c", INSIDE], self.project, stdin=json.dumps({"code": code, "state": self.saved}))
        try: back = json.loads(done["output"].rstrip().split("\n")[-1])
        except ValueError: back = {"out": done["output"], "error": f"stopped: the limit for {done['stopped']} was reached" if done["stopped"] else "the program ended without an answer", "final": False, "value": "", "state": self.saved}
        self.saved = back["state"]; out = back["out"]; cut = len(out) - self.most
        if cut > 0: out = out[:self.most] + f"\n[cut here: {cut} more characters]"
        self.note("python", {"code": code}, {"result": out, "error": back["error"], "seconds": done["seconds"]})
        if back["error"]: raise RuntimeError((out + "\n" if out else "") + back["error"])
        return CodeOutput(output=back["value"] or None, logs=out, is_final_answer=back["final"])
