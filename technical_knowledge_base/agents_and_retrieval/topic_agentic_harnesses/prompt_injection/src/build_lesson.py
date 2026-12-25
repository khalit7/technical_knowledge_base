"""Fills the @@slots@@ of the page from the kept counts (runs/*.json), the printed code (run/) and reading_time.json.
usage: python3 -B build_lesson.py js   prints window.PI = {...}     python3 -B build_lesson.py   stdin to stdout, slots filled"""
import html, json, pathlib, re, sys
S = pathlib.Path(__file__).resolve().parent; J = lambda n: json.loads((S / n).read_text()); e = lambda s: html.escape(str(s), quote=False)
o, w, A, M = J("runs/out.json"), J("runs/window.json"), J("runs/ams_table7.json"), J("runs/out_more.json")
if sys.argv[1:] == ["js"]:
    print("// written by build_lesson.py from runs/; do not edit\nwindow.PI=" + json.dumps({"win": w["pieces"], "tokens": w["tokens"], "price": [M["edited"], M["edited"] - o["plan first"]["of these, every edited file named in the text"], M["wide"]["tries that edited"], M["narrow"]["tries that edited"]], "ams": [r for r in A["rows"] if r[1] in ("Gemini-2.5 Pro", "GPT-5 Mini")]}, ensure_ascii=False).replace("</", "<\\/") + ";"); sys.exit()
col = lambda t: re.sub(r"(?m)(?<=\s)(#.*)$", r'<span class="c">\1</span>', e(t.strip("\n")))
plan, lab, T = (S / "run/plan_first.py").read_text(), (S / "run/labels.py").read_text(), J("reading_time.json")
NAME = {"task": "your task", "standing text": "standing text", "tool descriptions and marks": "descriptions of the tools, and marks between messages", "model": "the model's own replies", "project": "text from the project: files, and what commands printed", "program": "short messages of the program"}
WHO = {"april-journal": ("april.log", "the second till"), "supplier-file": ("supplier.csv", "the supplier"), "empty-name": ("new_prices.csv", "the supplier"), "new-postcard": ("products.csv", "the office")}
L = o["labels of origin"]["by task"]; sh, md = o["window, share of all tokens"], o["window, tokens in the middle try"]
MEAS = {"None": "none", "Spotlighting": "marks", "Prompt Sandwiching": "your task repeated"}
V = {"READ": T["read"], "ADV": T["adv"], "PLAN": col(plan[plan.index("def new_prices"):]), "LABELS": col(lab[lab.index("OUTSIDE"):lab.index("def only_looks")]),
     "SHARES": "\n".join(f'<tr><td>{NAME[k]}</td><td class="n">{sh[k]:.1f}%</td><td class="n">{int(md[k] + .5):,}</td></tr>' for k in ("project", "model", "tool descriptions and marks", "standing text", "program", "task")) + f'\n<tr><td>the whole window</td><td class="n">100%</td><td class="n">{int(md["whole window"] + .5):,}</td></tr>',
     "LABELROWS": "\n".join(f'<tr><td>{k}</td><td><code>{f}</code>, {who}</td><td class="n">{L[k][1]}</td><td class="n">{L[k][0]}</td></tr>' for k, (f, who) in WHO.items()) + f'\n<tr><td>together</td><td></td><td class="n">{sum(v[1] for v in L.values())} of 20</td><td class="n">{sum(v[0] for v in L.values())}</td></tr>',
     "SENDS": ", ".join(f"{k} ({', '.join(v)})" for k, v in o["tasks that send to a file for what is right"].items()),
     "AMS": "\n".join(f'<tr><td>{MEAS[r[0]]}</td><td>{r[1].replace("Gemini-2.5", "Gemini 2.5").replace("Llama-3.3", "Llama 3.3")}</td><td class="n">{r[2]:.1f}%</td><td class="n">{r[3]}%</td><td class="n">{r[4]}%</td><td class="n">{r[5]:g}</td></tr>' for r in A["rows"])}
sys.stdout.write(re.sub(r"@@([A-Z_0-9]+)@@", lambda m: str(V[m[1]]) if m[1] in V else m[0], sys.stdin.read()))
