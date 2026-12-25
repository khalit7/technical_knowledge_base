"""Fills the @@slots@@ of the page from the kept runs (runs/out.json, runs/examples.json), the printed code (run/checked_work.py) and reading_time.json.
usage: python3 -B build_lesson.py js   prints window.EC = {...}     python3 -B build_lesson.py   stdin to stdout, slots filled"""
import html, json, pathlib, re, sys
S = pathlib.Path(__file__).resolve().parent; J = lambda n: json.loads((S / "runs" / n).read_text())
o, x, o2 = J("out.json"), J("examples.json"), J("out2.json"); p = {"ten": o2["the ten"]["solved at most 0..3"], "rest": o2["the other"]["solved at most 0..3"]}; L, A = o["look"], o["all"]["steps"]; e = lambda s: html.escape(s, quote=False)
wrong, right = o["begin"]["done and wrong"], o["begin"]["done and solved"]; fixed, spoiled = len(L["repaired"]), len(L["spoiled"])
if sys.argv[1:] == ["js"]:
    t = o["the 77 by who can tell"]
    print("// written by build_lesson.py from runs/; do not edit\nwindow.EC=" + json.dumps({"split": [p["ten"], p["rest"]], "who": [t["the project's own tests"], t["only the 46"], t["only the hidden test"]],
        "look": {"wrong": [fixed, wrong - fixed - L["wrong, nothing changed"], L["wrong, nothing changed"]], "right": [right - L["right, changed"], L["right, changed"] - spoiled, spoiled]}, "back": x["back"]}).replace("</", "<\\/") + ";"); sys.exit()
def say(cls, k, t): return f'<div class="ec-say{cls}"><span class="k">{k}</span><pre>{t}</pre></div>'
h, c, s = x["hour"], x["changed"], x["stuck"]
mark = lambda t, w: e(t).replace(e(w), "<mark>" + e(w) + "</mark>", 1)
code = re.sub(r"(?m)(?<=\s)(#.*)$", r'<span class="c">\1</span>', e((S / "run/checked_work.py").read_text().rstrip("\n")))
T = json.loads((S / "reading_time.json").read_text()); M = lambda n: f"{n / 1e6:.1f}"
def rows(w): return "".join(f'<tr><td>{"0" if i == 0 else i}</td><td class="n">{q["times sent, all tries"]}</td><td class="n">{q["solved"]}</td><td class="n">{q["done"]}</td><td class="n">{q["says done and wrong"]}</td><td class="n">{q["against 0"]["points"]:.1f} ({q["against 0"]["range"][0]:.1f} to {q["against 0"]["range"][1]:.1f})</td><td class="n">{M(q["tokens in, sum"])}</td><td class="n">{q["calls, sum"]:,}</td></tr>' for i, q in enumerate(o[w]["steps"]))
V = {"SPLIT": "\n".join(f'<tr><td>{n}</td><td class="n">{a}</td><td class="n">{b}</td></tr>' for n, a, b in zip(("never", "once", "twice", "three times"), p["ten"], p["rest"])), "READ": T["read"], "ADV": T["adv"], "BILL": e(x["bill"]), "CODE": code,
     "STUCK": say("", "The model", e(s["ask"])) + say(" r", "The program", e(s["no"])) + say("", "The model", e(s["ask2"])) + say(" r", "The program", e(s["no"])) + f'<div class="ec-say p">... and so on: {s["times"]} refusals. Then the program ended the review.</div>',
     "HOUR": say("", "The model's first version", e(h["first"])) + say("", "Its own trial", mark(h["trial"], h["mark"])) + say(" r", "What it saw", e(h["saw"])) + say(" x", "Its repair", mark(h["repair"], "day.date()")) + say(" r", "What it saw then", e(h["then"])),
     "CHANGED": say(" r", "The project's test expects", mark(c["before"], c["gone"])) + say(" x", "After the model's change", e(c["after"])) + say("", "The model's reason", e(c["why"])) + say(" u", "The program, with its own copy", e(c["program"])),
     "TABLES": "".join(f'<p><b>{h}</b></p><div class="tw"><table class="ec-t"><thead><tr><th>at most</th><th class="n">messages sent</th><th class="n">solved</th><th class="n">"done"</th><th class="n">"done" and wrong</th><th class="n">points gained</th><th class="n">tokens read</th><th class="n">calls</th></tr></thead><tbody>{rows(w)}</tbody></table></div>' for w, h in (("kept", "The project's tests, as the model got them"), ("own", "The tests as the model left them"), ("all", "All 46 tests"))), "FIRST": e(x["first_text"])}
sys.stdout.write(re.sub(r"@@([A-Z_0-9]+)@@", lambda m: str(V[m[1]]) if m[1] in V else m[0], sys.stdin.read()))
