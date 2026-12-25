"""Run B: the same small change in a file that grows, one reply. usage: python3 -B run_b.py [draws]   Writes out_b.jsonl."""
import difflib, json, pathlib, shutil, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor
import run_a as R
F, S = R.finch, R.S
LONG = {1: ["money"], 3: ["basket", "money", "catalog"], 6: ["basket", "catalog", "hours", "money", "journal", "members"], 11: ["basket", "catalog", "hours", "journal", "members", "money", "offers", "receipt", "stock", "tax", "till"]}
START = R.B.BIG / "tasks/five-cents/start"; WRONG = '    return f"{sign}{euros}.{rest}"'
TOOL = {"whole": "write_file", "exact": "edit_file", "patch": "apply_patch", "shell": "run_command"}
TEST = """import ast,sys
t=ast.parse(open('kiosk/shop.py').read()); f=[n for n in t.body if isinstance(n,ast.FunctionDef) and n.name=='format_money']
g={}; exec(compile(ast.Module(f,[]),'x','exec'),g); f=g['format_money']
print(all(f(c)==w for c,w in ((5,'0.05'),(350,'3.50'),(-5,'-0.05'),(0,'0.00'),(1234,'12.34'),(-110,'-1.10'))),end='')"""
def text(n): return "\n\n".join((START / f"kiosk/{m}.py").read_text().rstrip("\n") for m in LONG[n]) + "\n"
def one(form, n, seed):
    file = text(n); assert file.count(WRONG) == 1
    s = F.Settings(model="small", server=R.SERVER, tools=(TOOL[form],), seed=seed, extra={"chat_template_kwargs": {"enable_thinking": False}, "max_tokens": 12000})
    messages = [{"role": "system", "content": F.SYSTEM}, {"role": "user", "content": "format_money(5) in kiosk/shop.py returns '0.5'. Five cents should be '0.05'. Please fix it, and change nothing else."},
                {"role": "assistant", "content": "<tool_call>\n<function=read_file>\n<parameter=path>\nkiosk/shop.py\n</parameter>\n</function>\n</tool_call>"}, {"role": "tool", "content": file}]
    r = F.ask_model(messages, s, [F.TOOLS[TOOL[form]]]); calls = F.find_calls(r["text"])
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="finch_")); project = S.copy_project(START, tmp); (project / "kiosk/shop.py").write_text(file)
    try:
        R.CTX[str(project)] = {"state": R.inside({"name": "state"}, project), "check": False}; results = [R.act(a, b, project, s)["result"] for a, b in calls[:3]]
        after = R.inside({"name": "state"}, project).get("kiosk/shop.py", {}); new = after.get("text") or ""
        works = S.run(["python3", "-c", TEST], project)["output"] == "True"
    finally: R.CTX.pop(str(project), None); shutil.rmtree(tmp, ignore_errors=True)
    d = [l for l in difflib.ndiff(file.split("\n"), new.split("\n")) if l[0] in "+-"]; other = [l for l in d if "euros}" not in l and "rest" not in l]
    return dict(form=form, modules=n, lines=file.count("\n"), seed=seed, tokens_in=r["tokens_in"], tokens_out=r["tokens_out"], seconds=r["seconds"], finish=r["finish"], calls=[c[0] for c in calls], results=results, changed=new != file, error=after.get("error"), works=works, diff=d[:60], lines_removed=sum(l[0] == "-" for l in d), lines_added=sum(l[0] == "+" for l in d), other=len(other), reply=r["text"] if len(r["text"]) < 3000 else r["text"][:1500] + "\n[...]\n" + r["text"][-800:])
if __name__ == "__main__":
    draws = int(sys.argv[1]) if len(sys.argv) > 1 else 20; jobs = [(f, n, k) for k in range(1, draws + 1) for n in LONG for f in TOOL]; out = open("out_b.jsonl", "w"); lock = threading.Lock(); start = time.time()
    def go(j):
        r = one(*j)
        with lock: out.write(json.dumps(r) + "\n"); out.flush()
    with ThreadPoolExecutor(16) as ex: list(ex.map(go, jobs))
    print(len(jobs), "in", round(time.time() - start), "s")
