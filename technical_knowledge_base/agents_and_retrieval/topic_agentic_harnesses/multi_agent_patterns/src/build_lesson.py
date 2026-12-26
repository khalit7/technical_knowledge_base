"""Fills the @@slots@@ of the page from the kept runs (runs/out.json, runs/examples/), the set-ups' own texts (runs/run9.py, features.py), the printed file (run/) and reading_time.json.
usage: python3 -B build_lesson.py js   prints window.SA = {...}     python3 -B build_lesson.py   stdin to stdout, slots filled"""
import ast, html, json, pathlib, re, sys
S = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(S / "runs")); import features
O = json.loads((S / "runs/out.json").read_text()); e = lambda s: html.escape(str(s), quote=False); r0 = lambda x: int(x + .5) if x >= 0 else -int(-x + .5); n = lambda x: f"{x:,}"; k3 = lambda x: n(int(round(x, -3)))
src = (S / "runs/run9.py").read_text(); T9 = {}      # the texts of the set-ups, read out of run9.py without running it
for node in ast.parse(src).body:
    if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) and node.targets[0].id in ("FORM", "COUNTS", "FILES", "AUDIT", "LEAD", "AGAIN", "GOOD", "VAGUE", "QUESTION", "BACK", "HELPER", "SEND", "ASK"):
        class finch: tool = staticmethod(lambda name, text, **a: text)
        exec(compile(ast.Module([node], []), "run9", "exec"), {"finch": finch, "__builtins__": __builtins__, **T9}, T9)
B = [O.get("batch 1", {}), O.get("batch 2", {})]
import slots
if sys.argv[1:] == ["js"]: print("// written by build_lesson.py from runs/; do not edit\nwindow.SA=" + json.dumps({"bars": slots.bars(B, r0)}).replace("</", "<\\/") + ";"); sys.exit()
T = json.loads((S / "reading_time.json").read_text()); code = re.sub(r"(?m)(?<=\s)(#.*)$", r'<span class="c">\1</span>', e((S / "run/helper.py").read_text().rstrip("\n")))
V = {"READ": T["read"], "ADV": T["adv"], "HELPERCODE": code, "P_AUDIT": e(T9["AUDIT"]), "P_LEAD": e(T9["LEAD"].strip()) + "\n\n" + e("The tool ask_reader: " + T9["ASK"]), "P_AGAIN": e(T9["AGAIN"]), "P_REVIEW": e(T9["QUESTION"]), "P_HELPER": e(T9["HELPER"]), "P_SEND": e(T9["SEND"].strip()), "P_GOOD": e(T9["GOOD"].format(f="tax")), "P_VAGUE": e(T9["VAGUE"].format(f="tax")),
     "HO_X": "1.8", "HO_CLAIM": "14", "COREROWS": "".join(f'<tr><td><a href="#{i}">{a}</a></td><td>{b}</td></tr>' for i, a, b in json.loads((S / "core.json").read_text())),
     "A_FEATURES": "".join(f"<tr><td>{e(f['name'])}</td><td>{e(f['wish'])}</td><td>{e(f['agreed'])}</td></tr>" for f in features.F if not f["practice"])}
V |= slots.more(B, O, e, r0, n, k3)
sys.stdout.write(re.sub(r"@@([A-Z_0-9]+)@@", lambda m: str(V.get(m[1], m[0])), sys.stdin.read()))
