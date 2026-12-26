"""Fills the @@slots@@ of the page from runs16/, run16/ and reading_time.json.
usage: python3 -B build_lesson.py js   prints window.SD = {...}     python3 -B build_lesson.py   stdin to stdout, slots filled"""
import html, json, pathlib, re, sys
S = pathlib.Path(__file__).resolve().parent; J = lambda n: json.loads((S / n).read_text()); F = J("runs16/facts16.json"); O = J("runs16/order.json"); T = J("runs16/turns.json"); X = J("runs16/more.json"); front = J("runs16/front.json")
RUNS = [k for k in F if re.fullmatch(r"(mend|bare|edits|turns|money)\d", k)]
if sys.argv[1:] == ["js"]:
    D = {"front": [[k, v["standing"], v["tools"], v["messages"]] for k, v in F["front"].items()], "runs": [[k, F[k]["subtype"] == "success", F[k]["repaired"]] for k in RUNS]}
    print("// written by build_lesson.py from runs16/; do not edit\nwindow.SD=" + json.dumps(D) + ";"); sys.exit()
def code(n):
    out = []
    for l in (S / "run16" / n).read_text().rstrip().split("\n"):
        m = re.match(r"(.*?)((?:^|\s)#(?![^\"]*\"[,)]).*)?$", l); out.append(html.escape(m[1], quote=False) + (f'<span class="c">{html.escape(m[2], quote=False)}</span>' if m[2] else ""))
    return "\n".join(out)
def table(head, rows, cls=""):
    th = "".join(f'<th{" class=n" if h.startswith("*") else ""}>{h.lstrip("*")}</th>' for h in head); return f'<div class="tw"><table class="sd-t{cls}"><thead><tr>{th}</tr></thead><tbody>\n' + "\n".join("<tr>" + "".join(f'<td{" class=n" if h.startswith("*") else ""}>{c}</td>' for h, c in zip(head, r)) + "</tr>" for r in rows) + "\n</tbody></table></div>"
short = lambda t: t.replace("mcp__kiosk__", ""); path = lambda a: a.get("path") or a.get("file_path") or a.get("command").replace("python3 -m ", "")
told = [l.split() for l in O["printed"].split("\n") if l.startswith(("hook", "callback"))]; hook = [(w[1], " ".join(w[2:])) for w in told if w[0] == "hook"]; back = [w[1] for w in told if w[0] == "callback"]
BY = ["5, reading in the folder: yes", "5, allowed: yes", "5, allowed: yes", "<b>6, callback: yes</b>", "0, path forbidden: <b>no</b>", "<b>1, hook: no</b>", "<b>6, callback: no</b>"]; rows = []
for i, (c, by) in enumerate(zip(O["calls"], BY), 1):
    p = c["args"].get("path") or c["args"].get("file_path") or c["args"]["command"]; h = (c["tool"], p) in hook; b = c["tool"] in back and h; assert c["error"] == ("no</b>" in by); assert b == ("callback" in by)
    rows.append(f"<tr><td>{i}. <code>{short(c['tool'])}</code> {path(c['args'])}</td><td>{'yes' if h else '<b>not told</b>'}</td><td>{'yes' if b else ''}</td><td>{by}</td></tr>")
assert [len(hook), len(back), len(rows)] == [F["order"]["hook"], F["order"]["callback"], F["order"]["calls"]] == [6, 2, 7]
end = {"success": "success", "error_max_turns": "error_max_turns", "error_max_budget_usd": "error_max_budget_usd"}
def boxes(i, st): return f'<ol class="sd-way" id="{i}">' + "".join(f'<li class="{c}">' + (f'<span class="n">{n}</span>' if n else "") + f"<span>{t}</span></li>" for n, t, c in st) + "</ol>"
# section 4, closed box: the order; section 5: the reader's two functions before and after the lists
ORDER = '<ol class="sd-num" start="0" id="sd-way4">' + "".join(f"<li>{t}</li>" for t in ("<b>The tool's own check:</b> is the old text in the file? Is the place forbidden? If something is wrong: no.", "<b>A hook of yours</b> (section 5): no, or pass on.", "<b><code>disallowed_tools</code>:</b> an entry that fits: no.", "<b>Rules \u201calways ask\u201d:</b> one that fits: go to 6.", "<b>The mode:</b> <code>acceptEdits</code> and <code>bypassPermissions</code> can say yes here; <code>default</code> and <code>dontAsk</code> pass on.", "<b><code>allowed_tools</code>:</b> an entry that fits, or a call that needs none: yes.", "<b>Still open:</b> <code>dontAsk</code> says no. <code>default</code> asks a function of yours (section 5), if you have one; otherwise no.")) + "</ol>"
ORDER5 = boxes("sd-way5", [("1", '<b class="t">Your hook</b> is told about the call: no, or go on', "you"), ("2", '<b class="t">The lists</b> (section 4): forbidden: no; allowed: yes; or not decided', "rule"), ("3", '<b class="t">Your callback</b> is asked: yes or no', "you")])
def early():     # section 8: one call in time, and what a kill at each moment leaves
    k = J("runs16/number.json")["kills"]; fast = [x for x in k if x["seconds_for_a_reply"] == 0]; e = J("runs16/more.json")["killed right after the first call, model answers at once"]
    lost = [x["resumed"] for x in fast if x["seconds_after_sending"] == "0"] + [x["resume"][0] == 0 for x in e]; late = [x["resumed"] for x in fast if x["seconds_after_sending"] == "1"]; assert not any(lost) and all(late) and [len(lost), len(late)] == [7, 2]
    st = [("1", "The note is written.", "rule"), ("2", "The message is sent.", "rule"), ("\u2715", f"<b>Killed here:</b> the file holds only the note. <code>resume</code> finds no conversation ({len(lost)} of {len(lost)}).", "bad"), ("3", "The conversation is written for the first time.", "rule"), ("\u2715", f"<b>Killed here,</b> one second after 2: <code>resume</code> works ({len(late)} of {len(late)}).", "good")]
    assert [x["resumed"] for x in k if x["seconds_for_a_reply"] == 1] == [True] * 3; return boxes("sd-early", st)
def parts():     # the two functions of asked.py, word for word, without their print lines and without ask_person
    s = (S / "run16/asked.py").read_text(); s = s[s.index("NO = {"):s.index("options = ")]; s = s[:s.index("async def ask_person")] + s[s.index("async def callback"):]; s = "\n".join(re.sub(r" {3,}#", "  #", l) for l in s.split("\n") if "print(" not in l)
    s = html.escape(s.strip() + "\n\n# in the options:\nhooks={\"PreToolUse\": [HookMatcher(hooks=[hook])]},\ncan_use_tool=callback", quote=False); return re.sub(r"(#.*)", r'<span class="c">\1</span>', s)
short4 = [re.sub(r"<td>\d\. ", "<td>", rows[i]).replace("5, allowed: yes", "the lists: yes").replace("6, ", "").replace("1, ", "") for i in (2, 3, 5, 6)]
O4 = J("runs16/modes.json"); four = []
for k, c, w, a in (("README.md", "<code>Read</code> README.md", "none: reading in the folder needs no entry", "yes"), ("money.py", "<code>Edit</code> kiosk/money.py", "<code>allowed_tools</code>", "yes"), ("tests", "<code>Edit</code> tests/test_money.py", "<code>disallowed_tools</code>", "no"), ("outside", "<code>Edit</code> a file outside the folder", "the mode <code>dontAsk</code>", "no")):
    assert O4["the line: " + k]["refused"] == (a == "no"); four.append(f'<tr><td>{c}</td><td>{w}</td><td><b class="{"y" if a == "yes" else "no"}">{a}</b></td></tr>')
A_ = J("runs16/saved.json")["after"]; assert A_["saved_when_killed"] == [["opening_hours", "send_message"], ["tool_use", "tool_result"]] and A_["messages_sent"] == 1; assert J("runs16/saved.json")["before"]["second"]["first_request"][2:6] == A_["second"]["first_request"][2:6] and J("runs16/saved.json")["before"]["messages_sent"] == 0
kill = [f"<tr><td>{x}</td><td>{y}</td></tr>" for x, y in (("the task", "the task"), ("call: <code>opening_hours</code>", "call: <code>opening_hours</code>"), ("result: 8:00 to 18:00", "result: 8:00 to 18:00"), ("a note: <code>send_message</code>, \u201cIt is repaired.\u201d, begins now", "call: <code>send_message</code>, \u201cIt is repaired.\u201d"), ("<b>nothing</b>", "<b>\u201cits outcome is unknown\u201d</b>"))]
heart = (S / "run16/checked.py").read_text().rstrip().split("\n"); a, b = [next(i for i, l in enumerate(heart) if t in l) for t in ("for sent_back", "still failing")]; heart = html.escape("\n".join(l[8:] for l in heart[a:b + 1]), quote=False)
w = [x[1] for x in F["saved_watch"]]; assert len(w) == 20 and all(x[0] for x in F["saved_watch"]); m = F["memory_MiB"]
sv = J("runs16/saved.json"); assert all("send_message" in json.dumps(sv[k]) for k in ("before", "before-1", "after", "after-1"))
V = {**{k.upper(): v for k, v in J("reading_time.json").items()}, "CODE_OWN": code("own.py"), "CODE_MEND": code("mend.py"), "CODE_TOOLS": code("kiosk_tools.py"), "CODE_CHECKED": code("checked.py"), "CODE_BARE": code("bare.py"), "CODE_HEART": heart, "CODE_BAREOPT": re.sub(r" {4,}(?=<span| *#)", "  ", code("bare.py").split("ClaudeAgentOptions(\n")[1].split(")\n\n")[0].replace("\n    ", "\n").strip()), "CODE_ASKED": code("asked.py"), "CODE_PARTS": parts(), "ORDER": ORDER, "ORDER5": ORDER5, "ORDERSHORT": "\n".join(short4), "FOURROWS": "\n".join(four), "KILLROWS": "\n".join(kill), "EARLY": early(),
    "N_OWN": F["lines"]["own.py"], "N_MEND": F["lines"]["mend.py"], "MEM": f"{min(m)} to {max(m)}", "WATCH": f"{min(w)} to {max(w)}", "ORDERROWS": "\n".join(rows), "REF4": html.escape(re.sub(r"<[^>]+>", "", O["calls"][4]["result"])), "REF5": html.escape(O["calls"][5]["result"].split("error: ")[1]), "REF6": html.escape(O["calls"][6]["result"]),
    "SESSIONS": F["total"]["sessions"], "DOLLARS": f"{F['total']['dollars']:.2f}",
    "RUNTABLE": table(["run", "report", "repaired", "*replies", "*calls", "*refused", "*first window", "*lines", "*seconds", "*dollars"], [[k, f"<code>{r['subtype']}</code>", "yes" if r["repaired"] else "<b>no</b>", r["replies"], r["calls"], r["refused"], f"{r['windows'][0]:,}", f"{r['down']}, {r['up']}", f"{r['seconds']:.1f}", f"{r['dollars']:.4f}"] for k, r in ((k, F[k]) for k in RUNS)]),
    "FRONTTABLE": table(["options", "*standing text", "*tools", "*their descriptions", "*notes and task", "the two notes", "the hook"], [[k, f"{v['standing']:,}", v["n_tools"], f"{v['tools']:,}", f"{v['messages']:,}", "both in it" if all(v["notes"]) else "not in it", "ran" if v["hook_ran"] else "did not run"] for k, v in F["front"].items()]) + '\n<p class="small">In characters. "The preset": Claude Code\'s own standing text asked for, and nothing from this computer.</p>',
    "FRONTTOOLS": ", ".join(f"<code>{t}</code>" for t in front["nothing set"]["tools"]),
    "ROUNDTABLE": table(["limit", "question 1", "question 2", "question 3", "*requests in all"], [[f"<code>{k.split(',')[0]}</code>"] + [f"<code>{e[0]}</code>" for e in v["ends"]] + [v["requests"]] for k, v in X.items() if "questions" in k]), "FAILTEXT": html.escape(X["the request fails (400)"]["ends"][0][3]),
    "TURNTABLE": table(["first reply", "*max_turns", "*replies", "*calls carried out", "*num_turns", "report", "file repaired"], [[k.split(",")[0].replace(" in each reply", "").replace(" in the first reply", ""), k.split("=")[1], v["replies"], v["calls"], v["num_turns"], f"<code>{v['subtype']}</code>", "yes" if v["changed"] else "no"] for k, v in T.items()])}
sys.stdout.write(re.sub(r"@@([A-Z_0-9]+)@@", lambda m: str(V[m[1]]), sys.stdin.read()))
