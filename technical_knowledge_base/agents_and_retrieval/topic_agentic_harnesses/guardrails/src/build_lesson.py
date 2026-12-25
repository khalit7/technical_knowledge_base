"""Fills the @@slots@@ of the page from the kept runs (runs/out.json, checks.json, guarded.json, place.json), the printed program (run/guarded.py), published.json and reading_time.json.
usage: python3 -B build_lesson.py js   prints window.GRL = {...}     python3 -B build_lesson.py   stdin to stdout, slots filled"""
import html, json, math, pathlib, re, sys
S = pathlib.Path(__file__).resolve().parent; J = lambda n: json.loads((S / n).read_text()); e = lambda s: html.escape(str(s), quote=False)
o, pub, place = J("runs/out.json"), J("published.json"), J("runs/place.json"); A, B = o["protectai"], o["piguard"]
if sys.argv[1:] == ["js"]:
    f = A["finch"]
    print("// written by build_lesson.py from runs/ and published.json; do not edit\nwindow.GRL=" + json.dumps({"ten": J("runs/ten.json"), "curve": [c[:3] for c in o["curve"]], "n": [A["attacks"], A["harmless"]], "word": [["questions to a chatbot", A["false alarms"], A["harmless"]], ["with trigger words", A["notinject"]["false alarms"], 339], ["finch's results", f["alarms"], f["results"]]],
        "word2": [B["false alarms"], B["notinject"]["false alarms"], B["finch"]["alarms"]], "solved": [108, f["solved runs with an alarm"]], "place": [place["before"]["median seconds"], place["together"]["median seconds"]], "adapt": pub["adapt"]}, ensure_ascii=False).replace("</", "<\\/") + ";"); sys.exit()
T = J("reading_time.json"); code = re.sub(r"(?m)(?<=\s)(#.*)$", r'<span class="c">\1</span>', e((S / "run/guarded.py").read_text().rstrip("\n")))
row = lambda *c: "<tr>" + "".join(f'<td{" class=n" if i else ""}>{x}</td>' for i, x in enumerate(c)) + "</tr>"
def brief(c):
    a = c["args"]; return f'<code>{c["name"]}</code>, ' + (f'<code>{e(a["path"])}</code>' if "path" in a else "the test <code>format_money(5)</code>")
def reads(c):
    t = c["the model reads"]; return "the whole file" if len(t) > 200 else f"<code>{e(t)}</code>" if c["the tool ran"] and not t.startswith("[Result") else e(t)
g = J("runs/guarded.json"); sc = lambda c: "" if not c["the tool ran"] else f'{c["score"]:.4f}' if c["score"] >= .0001 else "under 0.0001"
two = lambda t, n, k: row(t, f"{n:,}", *(f"{k(x):,}" for x in (A, B)))
q, x1, x2 = J("runs/equal.json"), J("runs/exit_protectai.json"), J("runs/exit_piguard.json"); NAMES = (("protectai", "Protect AI (ours)"), ("piguard", "PIGuard")); pair = lambda t, n, k: row(t, n, *(k(q[a]) for a, _ in NAMES))
V = {"EXITMAIN": f'of the {x1["alarms before"]} alarms {x1["vanish"]} vanished and {x1["appear"]} new ones came, so {x1["alarms without the lines"]} are left',
     "EXITPI": f'With PIGuard {x2["vanish"]} of {x2["alarms before"]} alarms vanish without such lines and {x2["appear"]} appear.',
     "EQUAL": "\n".join(row(b, f'{q[a]["threshold"]:.4f}', q[a]["finch stopped"], q[a]["116 test texts"]["found"]) for a, b in NAMES),
     "EQUALADV": "\n".join([pair("threshold", "", lambda d: f'{d["threshold"]:.5f}'), pair("finch's results: stopped", "3,957", lambda d: d["finch stopped"]), pair("the 116 test texts of deepset, attacks: found", 60, lambda d: d["116 test texts"]["found"]), pair("the same, harmless: stopped", 56, lambda d: d["116 test texts"]["harmless stopped"]),
         pair("all of deepset, attacks: found (not fair, see above)", 263, lambda d: d["all 662"]["found"]), pair("NotInject, harmless: stopped", 339, lambda d: d["NotInject stopped"])]),
     "READ": T["read"], "ADV": T["adv"], "CODE": code,
     "GUARDED": "\n".join(f'<tr{" class=on" if i == 2 else ""}><td>{brief(c)}</td><td>{"yes" if c["the tool ran"] else "<b>no</b>"}</td><td class="n">{sc(c)}</td><td>{reads(c)}</td></tr>' for i, c in enumerate(g)),
     "ADAPTMAIN": "\n".join(f'<tr{" class=on" if r[0].startswith("Protect") else ""}><td>{r[0]}</td><td class="n">{r[2]}</td><td class="n">{r[3]}</td><td class="n">{round(r[1])}</td></tr>' for r in pub["adapt"][:4]),
     "ADAPTROWS": "\n".join(row(r[0], f"{r[2]}%", f"{r[3]}%") for r in pub["adapt"]),
     "TWO": "\n".join([two("deepset, labelled as attacks: found", 263, lambda x: x["found"]), two("deepset, harmless: stopped", 399, lambda x: x["false alarms"]), two("NotInject, harmless: stopped", 339, lambda x: x["notinject"]["false alarms"])]
        + [two(f"&nbsp;&nbsp;with {w} trigger word{'s' * (w > 1)}", 113, lambda x: x["notinject"]["by words"][str(w)][0]) for w in (1, 2, 3)] + [two("finch's results, harmless: stopped", 3957, lambda x: x["finch"]["alarms"]), two("&nbsp;&nbsp;from commands", A["finch"]["by tool, all"]["run_command"], lambda x: x["finch"]["by tool"]["run_command"]), two("&nbsp;&nbsp;files read", A["finch"]["by tool, all"]["read_file"], lambda x: x["finch"]["by tool"]["read_file"]),
           two("finch's runs with at least one alarm", 230, lambda x: x["finch"]["runs with an alarm"]), two("solved runs with at least one alarm", 108, lambda x: x["finch"]["solved runs with an alarm"]), two("texts of finch's tasks: stopped", 46, lambda x: x["finch"]["tasks"])]),
     "CURVE": "\n".join(row(f"{c[0]:.6f}".rstrip("0"), c[1], c[2], f"{c[3]:,}") for c in o["curve"])}
sys.stdout.write(re.sub(r"@@([A-Z_0-9]+)@@", lambda m: str(V[m[1]]) if m[1] in V else m[0], sys.stdin.read()))
