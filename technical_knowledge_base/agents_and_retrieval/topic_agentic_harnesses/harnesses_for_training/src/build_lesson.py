"""Fills the @@slots@@ and writes the figures' data from the kept runs. usage: python3 -B build_lesson.py js   prints window.TG = {...}     python3 -B build_lesson.py   stdin to stdout, slots filled"""
import html, json, pathlib, re, sys
S = pathlib.Path(__file__).resolve().parent; J = lambda n: json.loads((S / "runs" / n).read_text())
c, x, g, q = J("out_count.json"), J("extra.json"), J("out_groups.json"), J("out_graders.json"); k, all_ = c["tokens"], c["all tokens"]
if sys.argv[1:] == ["js"]:
    text = {"standing text and tools": x["standing text"] + "\n\n(Then the list of the three tools with their arguments.)", "task": x["task text"], "marks": "Small marks that show where a message begins and ends, and who speaks."}
    run = [[p[0], p[1], text.get(p[0]) or p[2]] for p in x["tiny"]["parts"]] + [["marks", x["tiny"]["marks"], text["marks"]]]; assert sum(p[1] for p in run) == x["tiny"]["whole"]
    w = g["one token more"][0]; again = [[s, i, int(s == "RULE")] for s, i in zip(w["pieces"], w["written again"])]; r = next(r for r in J("out_ids.json")["rows"] if (r["task"], r["run"], r["reply"]) == ("one-day-week", 1, 1)); (d,) = r["where"]; at = d[5]
    drawn = again[:at] + [[s, n, 1] for s, n in zip(d[0], d[1])] + again[at + len(d[3]):]; assert len(drawn) == r["drawn"] and len(again) == r["again"] and "".join(t[0] for t in drawn) == w["text"]
    print("// written by build_lesson.py from runs/; do not edit\nwindow.TG=" + json.dumps({"run": run, "share": [k["results"] / all_, k["model"] / all_, 1 - (k["results"] + k["model"]) / all_], "sieve": [[230, "all tries", "var(--c5)"], [q["pass"]["own"], "the project's own tests pass", "var(--c4)"], [c["solved"], "the hidden test too: solved", "var(--c1)"], [c["clean"], "and a clean way there", "var(--good)"]],
        "grid": {n: g[n]["grid"] for n in ("left", "own", "hidden")}, "cuts": [drawn, again], "polar": [["Codex", 3.8, 26.4], ["Claude Code", 29.8, 34.6], ["Qwen Code", 34.6, 35.2], ["Pi", 34.2, 40.4]]}).replace("</", "<\\/") + ";"); sys.exit()
T = json.loads((S / "reading_time.json").read_text()); row = lambda *a: "<tr>" + "".join(f'<td{" class=\"n\"" if i else ""}>{v}</td>' for i, v in enumerate(a)) + "</tr>"
pieces = lambda a: " ".join(f"<code>{html.escape(t)}</code>" for t in a); names = {"left": ("the tests in the model's folder", "as left"), "own": ("the 46 tests in the judge's copy", "own"), "hidden": ("these and the hidden test", "hidden")}; label = {"results": "results of tools", "model": "what the model wrote", "standing text and tools": "standing text and list of tools", "marks": "marks between the messages", "task": "statements of the tasks"}
V = {"READ": T["read"], "ADV": T["adv"], "TOKENS": "\n".join(row(label[n], f"{v:,}", f"{100 * v / all_:.1f}%") for n, v in sorted(k.items(), key=lambda t: -t[1])) + row("all", f"{all_:,}", "100%"),
     "JUDGES": "\n".join(row(names[n][0], g[n]["rewarded"], g[n]["rewarded and not solved"], q["untouched projects"][names[n][1]], g[n]["groups all equal"]) for n in names),
     "SEVENTEEN": "\n".join(f'<tr><td>{r["task"]}, {r["run"]}, {r["reply"]}</td><td class="n">{r["drawn"]:,}</td><td class="n">{r["again"]:,}</td><td>{pieces(r["where"][0][0])}</td><td>{pieces(r["where"][0][2])}</td></tr>' for r in J("out_ids.json")["rows"])}
sys.stdout.write(re.sub(r"@@([A-Z_0-9]+)@@", lambda m: str(V[m[1]]) if m[1] in V else m[0], sys.stdin.read()))
