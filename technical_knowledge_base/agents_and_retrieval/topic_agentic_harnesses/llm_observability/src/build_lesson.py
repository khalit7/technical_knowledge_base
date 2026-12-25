"""Fills the @@slots@@ of the page from the kept runs (runs/out.json, spans.json, twenty.json, april.json, run/redact.json), the printed code (run/traced.py) and reading_time.json.
usage: python3 -B build_lesson.py js   prints window.TR = {...}     python3 -B build_lesson.py   stdin to stdout, slots filled"""
import html, json, pathlib, re, sys
S = pathlib.Path(__file__).resolve().parent; J = lambda n: json.loads((S / n).read_text()); e = lambda s: html.escape(str(s), quote=False)
o, spans, W, red = J("runs/out.json"), J("runs/spans.json"), J("runs/twenty.json")["read"], J("run/redact.json"); R = o["run"]; calls = [s for s in spans if s["k"] == "t"]; says = [s for s in spans if s["k"] == "m"]
cut = lambda s, n: s if len(s) <= n else s[:n * 2 // 3].rstrip() + f"\n[... {len(s) - n} characters not shown here ...]\n" + s[-(n // 3):].lstrip()
bad = lambda s: s["result"].startswith("Error") or bool(re.search(r"\[exit code [1-9]", s["result"]))
def arg(a): return a.get("path") or re.sub(r"\s+", " ", a.get("command", ""))
if sys.argv[1:] == ["js"]:
    rows = [{"k": s["k"], "n": s["n"], "t": s["t"], "s": s["s"], **({"in": s["in"], "c": s["cached"], "out": s["out"], "x": cut(s["says"], 700)} if s["k"] == "m" else {"name": s["name"], "a": arg(s["args"])[:160], "x": cut(s["result"], 420), "bad": int(bad(s)), **({"old": cut(s["args"]["old"], 700), "new": cut(s["args"]["new"], 900)} if "old" in s["args"] else {})})} for s in spans]
    print("// written by build_lesson.py from runs/; do not edit\nwindow.TR=" + json.dumps({"spans": rows, "total": R["seconds"], "money": R["money"], "tin": R["tokens in"], "cached": R["cached"], "new": R["new"], "tout": R["tokens out"], "twenty": [[w["run"].rsplit("_", 1)[0], a, b] for w, (_, a, b) in zip(W, o["twenty"]["in steps"])],
        "signs": [[k, v["tries"], v["failed"]] for k, v in o["signs"].items()], "red": {"items": red["items"], "left": {k: red[k]["left"] for k in ("nothing", "without the prompt", "patterns", "allow-list")}, "bytes": {k: red[k]["bytes"] for k in ("nothing", "without the prompt", "patterns", "allow-list")}, "span": red["one span"]}}, ensure_ascii=False).replace("</", "<\\/") + ";"); sys.exit()
c3 = calls[2]; assert c3["args"] == {"path": "data/april.log"}; d = lambda x: f"${x:.5f}"
code = re.sub(r"(?m)(?<=\s)(#.*)$", r'<span class="c">\1</span>', e((S / "run/traced.py").read_text().rstrip("\n")))
M, T = R["money"], json.loads((S / "reading_time.json").read_text())
idx = next(i for i, s in enumerate(spans) if s is c3) + 2
field = lambda k, v, w: f"<tr><td><code>{k}</code></td><td>{v}</td><td>{w}</td></tr>"
task = J("runs/task.json")
V = {"READ": T["read"], "ADV": T["adv"], "CODE": code, "TASK": e(task["task"]), "LAST": e(says[-1]["says"]),
     "SPAN": '<table class="tr-t two"><thead><tr><th>field</th><th>value</th><th>what for</th></tr></thead><tbody>' + field("run", "7c41d09e", "which run; an example, a new one at each start") + field("id", idx, "its number") + field("parent", 1, "the span it belongs to: the run") + field("name", "execute_tool read_file", "what was done") + field("start", f'{c3["t"]:.2f}', "when it began")
        + field("end", f'{c3["t"] + c3["s"]:.2f}', "when it ended: it took less than a tenth of a second") + field("args", '{"path": "data/april.log"}', "a fact: what the model asked for") + field("result", "20,000 characters of the file, then: [cut here: 3438 more characters]", "a fact: what the model got to see") + "</tbody></table>",
     "COSTTABLE": '<div class="tw"><table class="tr-t"><thead><tr><th>kind</th><th class="n">tokens</th><th class="n">dollars</th></tr></thead><tbody>' + "".join(f'<tr><td>{n}</td><td class="n">{t:,}</td><td class="n">{d(M[k])}</td></tr>' for n, t, k in (("written to the cache", R["new"], "written to the cache"), ("read from the cache", R["cached"], "read from the cache"), ("output", R["tokens out"], "output")))
        + f'<tr><td><b>together</b></td><td class="n">{R["new"] + R["cached"] + R["tokens out"]:,}</td><td class="n"><b>{d(M["with a cache"])}</b></td></tr></tbody></table></div>',
     "TWENTY": "\n".join(f'<tr><td>{w["run"].replace("_", ", run ")}</td><td class="n">{a}</td><td class="n">{b or "never"}</td><td>{e(w["what"])}</td></tr>' for w, (_, a, b) in zip(W, o["twenty"]["in steps"])),
     "SIGNS": "\n".join(f'<tr><td>{e(k).replace("all tries", "all runs")}</td><td class="n">{v["tries"]}</td><td class="n">{v["failed"]}</td><td class="n">{100 * v["failed"] / v["tries"]:.0f}%</td><td class="n">{v["failed without a word"]}</td></tr>' for k, v in o["signs"].items())}
sys.stdout.write(re.sub(r"@@([A-Z_0-9]+)@@", lambda m: str(V[m[1]]) if m[1] in V else m[0], sys.stdin.read()))
