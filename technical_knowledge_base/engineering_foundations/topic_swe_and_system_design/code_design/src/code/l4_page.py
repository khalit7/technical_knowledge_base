"""Lesson 4's page data: reads this page's runs (src/runs/l4_*.json, written by src/lab/run_steps.py, src/lab/ai_test/run_ai.py
and src/lab/review_probe/test_r7_blocking.py) and the refactor's step files, and writes
  - parts/23_js_l4_data.js (window.L4: the figures' data), and
  - out/l4.json ({"tokens": {NAME: text}}: every measured number the prose quotes, filled into @NAME@ by build.sh).
Run by build.sh; stdlib only."""
import ast
import html
import json
import re
from pathlib import Path

SRC = Path(__file__).resolve().parents[1]
RUNS, LAB = SRC / "runs", SRC / "lab"
WORLD = SRC.parents[1] / "src" / "world"
steps = json.loads((RUNS / "l4_steps.json").read_text())
ai = json.loads((RUNS / "l4_ai_test.json").read_text())
r7 = json.loads((RUNS / "l4_review7.json").read_text())

S = steps["steps"]
fx = steps["fixes"]
T = {}


def tok(name, value):
    T[name] = str(value)


def num(x, nd=1):
    return f"{x:.{nd}f}"


# the handler before and after
h0, h10 = S[0]["handler"], S[10]["handler"]
tok("H0_LINES", h0["lines"]); tok("H0_CC", h0["cc"]); tok("H10_LINES", h10["lines"]); tok("H10_CC", h10["cc"])
tok("REG0", S[0]["region_lines"]); tok("REG10", S[10]["region_lines"])
ruff0 = {f["code"]: f["message"] for f in S[0]["ruff"]}
tok("H0_RUFF_CC", re.search(r"\((\d+) > 10\)", ruff0["C901"]).group(1))
tok("H0_STMTS", re.search(r"\((\d+) > 50\)", ruff0["PLR0915"]).group(1))
tok("RUFF_LAST", max(k for k in range(11) if S[k]["ruff"]) )
tok("RUFF_CLEAN", min(k for k in range(11) if not S[k]["ruff"]))
# tests
tok("T_N", S[0]["tests"]["n"]); tok("T_S", num(S[0]["tests"]["pytest_s_median"]))
tok("T_S_MIN", num(min(s["tests"]["pytest_s_median"] for s in S))); tok("T_S_MAX", num(max(s["tests"]["pytest_s_median"] for s in S)))
tok("REPEATS", steps["repeats"])
assert all(s["tests"]["same_in_every_repeat"] for s in S)
assert all(s["tests"]["passed"] == s["tests"]["n"] for s in S if s["step"] != 8) and S[8]["tests"]["failed"] == ["test_04_no_token_and_empty_content_is_422"]
assert S[8]["tests_after_decision"]["passed"] == 14
tok("TD_ADD", S[8]["test_diff"]["added"]); tok("TD_REM", S[8]["test_diff"]["removed"])
tok("S8_ADD", S[8]["diff"]["added"]); tok("S8_REM", S[8]["diff"]["removed"])
# concerns
c = steps["concerns_step0"]
tok("CH_LINES", c["lines"]["charge"]); tok("CH_RUNS", c["runs"]["charge"])
tok("ST_RUNS", c["runs"]["store"]); tok("RP_RUNS", c["runs"]["reply"]); tok("PL_RUNS", c["runs"]["plumbing"])
tok("PL_LINES", c["lines"]["plumbing"])
# the rewrite
rw = steps["rewrite"]
tok("RW_FAIL", len(rw["tests"]["failed"])); tok("RW_PASS", rw["tests"]["passed"]); tok("RW_LINES", rw["handler"]["lines"]); tok("RW_CC", rw["handler"]["cc"])
tok("RW_REG", rw["region_lines"])
assert steps["untested_outbox"]["step10"]["passed"] == 1 and steps["untested_outbox"]["rewrite"]["passed"] == 0
# the fixes
for k, p in (("step0", "0"), ("step10", "10")):
    tok(f"FA{p}_ADD", fx[k]["diff_A"]["added"]); tok(f"FA{p}_REM", fx[k]["diff_A"]["removed"])
    tok(f"FB{p}_ADD", fx[k]["diff_B"]["added"])
    assert len(fx[k]["before"]["failed"]) == 4 and fx[k]["A"]["failed"] == ["test_14_stalled_model_with_no_token_is_503_and_refunded"]
    assert fx[k]["AB"]["passed"] == fx[k]["AB"]["n"]
tok("FA0_CHANGED", fx["step0"]["diff_A"]["added"] + fx["step0"]["diff_A"]["removed"])
dA = fx["step10"]["diff_A"]["diff"].splitlines()[2:]
minus = [l[1:].strip() for l in dA if l.startswith("-")]
plus = [l[1:].strip() for l in dA if l.startswith("+")]
moved = sum(1 for l in minus if l in plus)               # lines that only moved (into the try), compared without indentation
assert moved == len(minus) - 1 and [l for l in minus if l not in plus][0].startswith("MODEL_ERRORS")
tok("FA10_MOVED", moved); tok("FA10_NEW", fx["step10"]["diff_A"]["added"] - moved)
tok("REFUND0", (LAB / "fixes/step0_fixAB.py").read_text().count("refund_credits("))
tok("REFUND10", (LAB / "fixes/step10_fixAB.py").read_text().count("refund_credits("))
tok("V3_S", num(fx["step10"]["AB"]["pytest_s_median"]))
# Turn, the deep module: what the handler calls, and what sits behind it
f10 = S[10]["functions"]
tree = ast.parse((LAB / "steps/step10.py").read_text())


def params(fn):
    a = [x.arg for x in fn.args.args + fn.args.kwonlyargs if x.arg not in ("self", "cls")]
    return len(a)


blocks = []
for node in tree.body:
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name in f10:
        blocks.append({"name": node.name, "params": params(node), "lines": node.end_lineno - node.lineno + 1, "kind": "function"})
    if isinstance(node, ast.ClassDef) and node.name == "Turn":
        meths = [m for m in node.body if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef))]
        blocks.append({"name": "Turn", "kind": "class", "lines": sum(m.end_lineno - m.lineno + 1 for m in meths),
                       "params": sum(params(m) for m in meths if m.name in ("open", "events")),
                       "methods": [{"name": m.name, "params": params(m), "lines": m.end_lineno - m.lineno + 1} for m in meths]})
turn = next(b for b in blocks if b["name"] == "Turn")
tok("TURN_PARAMS", turn["params"]); tok("TURN_LINES", turn["lines"])
tok("OPEN_LINES", f10["Turn.open"]["lines"]); tok("EVENTS_LINES", f10["Turn.events"]["lines"]); tok("OPEN_CC", f10["Turn.open"]["cc"])
# the import graph of the world's app (chatapp v3)
graph = {}
for p in sorted((WORLD / "app/v3/chatapp").glob("*.py")):
    if p.stem == "__init__":
        continue
    deps = set()
    for n in ast.walk(ast.parse(p.read_text())):
        if isinstance(n, ast.ImportFrom) and n.level == 1:
            if n.module:
                deps.add(n.module)
            else:
                deps |= {a.name for a in n.names}
    graph[p.stem] = sorted(deps)
assert not any("main" in v for v in graph.values())
tok("MODULES", len(graph))
# the AI-written test, the blocking diff
assert ai["before_fix"]["summary"].startswith("1 passed") and ai["after_fix"]["summary"].startswith("1 passed")
tok("AI_S", ai["before_fix"]["summary"].split(" in ")[1].rstrip("s"))
tok("R7_OK", num(r7["app_client"]["total_s_median"], 2)); tok("R7_BLOCK", num(r7["diff_blocking"]["total_s_median"], 2))
tok("R7_H_OK", round(r7["app_client"]["health_s_median"] * 1000)); tok("R7_H_BLOCK", round(r7["diff_blocking"]["health_s_median"] * 1000))
# versions and setup
v = steps["versions"]
for k in ("pytest", "testcontainers", "fastapi", "httpx", "radon", "ruff", "uvicorn"):
    tok("V_" + k.upper(), v[k])
tok("RUN_DATE", steps["date"])
m = steps["machine"]
tok("MACHINE", f'{m["cpu"]}, Linux, Docker {m["docker"]}')
for s_ in S:
    k = s_["step"]
    tok(f"S{k}_L", s_["handler"]["lines"]); tok(f"S{k}_CC", s_["handler"]["cc"])
    tok(f"S{k}_ADD", s_.get("diff", {}).get("added", 0)); tok(f"S{k}_REM", s_.get("diff", {}).get("removed", 0))
tok("REF_CHANGED", sum(s_.get("diff", {}).get("added", 0) + s_.get("diff", {}).get("removed", 0) for s_ in S))
tok("MODULES_OTHER", len(graph) - 1)
tok("SETUP", html.escape(steps["setup"]))


def esc_diff(d):
    """A unified diff as escaped HTML lines with classes a (added), d (removed), h (hunk header)."""
    out = []
    for line in d.splitlines()[2:]:
        cls = "a" if line.startswith("+") else "d" if line.startswith("-") else "h" if line.startswith("@@") else ""
        out.append(f'<span class="r {cls}">{html.escape(line)}</span>')
    return "".join(out)


tok("DIFF_FA10", esc_diff(fx["step10"]["diff_A"]["diff"]))
tok("DIFF_FB10", esc_diff(fx["step10"]["diff_B"]["diff"]))
tok("DIFF_FA0", esc_diff(fx["step0"]["diff_A"]["diff"]))
tok("DIFF_T8", esc_diff(S[8]["test_diff"]["diff"]))

tests = [n for n in re.findall(r"^def (test_\d\d_\w+)\(", (LAB / "tests_v1/test_send.py").read_text(), flags=re.M)]
assert len(tests) == S[0]["tests"]["n"] == 14
c_lab = (LAB / "concerns_step0.py").read_text()
assert "Line 1 is the `async def send_message` line" in c_lab
src0 = (LAB / "steps/step0.py").read_text().splitlines()
start = next(i for i, l in enumerate(src0) if l.startswith("async def send_message"))
handler0 = src0[start:start + h0["lines"]]
src10 = (LAB / "steps/step10.py").read_text().splitlines()
s10 = next(i for i, l in enumerate(src10) if l.startswith("async def send_message"))
handler10 = src10[s10 - 1:s10 + h10["lines"]]
data = {
    "steps": [{"step": s["step"], "name": s["name"], "lines": s["handler"]["lines"], "cc": s["handler"]["cc"], "region": s["region_lines"],
               "failed": s["tests"]["failed"], "n": s["tests"]["n"], "ruff": [f["code"] for f in s["ruff"]],
               "add": s.get("diff", {}).get("added", 0), "rem": s.get("diff", {}).get("removed", 0),
               "diff": "\n".join(s.get("diff", {}).get("diff", "").splitlines()[2:])} for s in S],
    "rewrite": {"lines": rw["handler"]["lines"], "cc": rw["handler"]["cc"], "failed": rw["tests"]["failed"], "messages": rw["tests"]["messages"]},
    "concerns": {"labels": [c["labels"][str(i)] for i in range(1, h0["lines"] + 1)], "names": c["names"], "lines": c["lines"], "runs": c["runs"],
                 "code": handler0},
    "handler10": handler10,
    "blocks": blocks,
    "graph": graph,
    "tests": tests,
    "r7": r7,
    "ai": ai,
    "ai_src": (LAB / "ai_test/test_ai_cut_refund.py").read_text().rstrip(),
    # fix A's diffs as line kinds (a added, d removed, h hunk header, c context) and indent, for the change map
    "fixmap": {k: [{"k": ("a" if l.startswith("+") else "d" if l.startswith("-") else "h" if l.startswith("@@") else "c"),
                    "i": len(l[1:]) - len(l[1:].lstrip()), "n": len(l[1:].strip())}
                   for l in fx[k]["diff_A"]["diff"].splitlines()[2:]] for k in ("step0", "step10")},
}
(SRC / "parts/23_js_l4_data.js").write_text("// written by src/code/l4_page.py from src/runs/l4_*.json and src/lab/steps/; do not edit by hand\n"
                                            "window.L4=" + json.dumps(data, ensure_ascii=True, separators=(",", ":")) + ";\n")
(SRC / "out").mkdir(exist_ok=True)
(SRC / "out/l4.json").write_text(json.dumps({"tokens": T}, indent=1, ensure_ascii=True) + "\n")
print(len(T), "tokens")
