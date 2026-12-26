"""The numbers and quotes in the lesson's text against runs16/. usage: python3 -B src/check_numbers.py (exit 1 on a problem)"""
import html, json, pathlib, re, sys
S = pathlib.Path(__file__).resolve().parent; J = lambda n: json.loads((S / "runs16" / f"{n}.json").read_text()); F = J("facts16"); bad = 0
page = (S.parent / "index.html").read_text(); page = page[page.index('id="t-read"'):page.index('id="t-adv"')]; T = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"</t[dhr]>|</p>|</pre>|</li>|<br>", " ", page))))
def has(t, why):
    global bad
    t = re.sub(r"\s+", " ", f"{t:,}" if isinstance(t, int) else t)
    if not re.search(r"(?<![\d,.])" + re.escape(t) + r"(?!\d|,\d)", T): bad += 1; print("NOT ON THE PAGE", why, "|", t)
def eq(a, b, why):
    global bad
    if a != b: bad += 1; print("DIFFERS", why, a, b)
G = lambda n, m, k: [F[f"{n}{i}"][k] for i in range(1, m + 1)]
m = F["mend1"]; eq([m["down"], m["up"], m["replies"], m["calls"], m["num_turns"], m["tool_ms"][0], round(m["seconds"], 1), round(m["dollars"] * 100, 1)], [8, 22, 3, 3, 4, 33, 4.9, 2.1], "mend1"); has("33 thousandths", "tool"); has("4.9 seconds, 2.1 cents", "mend1")
L = J("mend1")["lines"]; ours = [l for l in L if l["dir"] == "out" and (l["kind"] == "call" or l["says"] in ("initialize", "notifications/initialized", "tools/list"))]; eq(len(ours), 6, "six of the 22 for our tools"); eq([round(l["t"], 1) for l in L if l["kind"] == "call"], [1.4, 3.2, 3.9], "times")
eq([G("mend", 3, "repaired"), G("bare", 3, "repaired"), G("edits", 2, "repaired")], [[True] * 3, [False] * 3, [True] * 2], "repaired"); eq(G("mend", 3, "subtype") + G("bare", 3, "subtype") + G("edits", 2, "subtype"), ["success"] * 8, "eight success"); eq(G("bare", 3, "is_error") + G("bare", 3, "refused"), [False] * 3 + [1] * 3, "bare")
eq(G("turns", 2, "subtype") + G("money", 2, "subtype"), ["error_max_turns"] * 2 + ["error_max_budget_usd"] * 2, "errors"); eq(G("turns", 2, "repaired") + G("money", 2, "repaired"), [True] * 4, "four repaired"); eq(G("turns", 2, "replies") + G("turns", 2, "calls") + G("turns", 2, "num_turns"), [2, 2, 3, 3, 3, 3], "turns")
eq([round(100 * x, 2) for x in G("money", 2, "dollars")], [1.17, 1.13], "budget"); has("1.17 and 1.13 cents", "budget"); d = G("mend", 3, "dollars"); eq([round(100 * min(d), 1), round(100 * max(d), 1)], [1.3, 2.1], "cents"); has("1.3 to 2.1 cents", "cents"); eq([F["mend3"][k] for k in ("replies", "calls", "num_turns")], [3, 4, 5], "mend3"); eq(G("mend", 3, "replies"), [3] * 3, "3 replies")
for k in ("mend1", "mend2", "mend3", "bare1", "bare2", "bare3", "edits1", "edits2"): eq(F[k]["num_turns"], F[k]["calls"] + 1, "num_turns = calls + 1")
for k, v in J("turns").items():
    n = int(k.split("=")[1]); eq(v["num_turns"], v["calls"] + 1 if v["subtype"] == "success" else n + 1, k); eq(v["replies"] <= n, True, k)
f = F["front"]; has(f["nothing set"]["tools"], "tools"); eq([f["nothing set"]["n_tools"], f["nothing set"]["notes"], f["nothing set"]["hook_ran"], f["nothing from this computer"]["notes"], f["nothing from this computer"]["hook_ran"]], [12, [True, True], True, [False, False], False], "front"); s = lambda k: f[k]["standing"] + f[k]["tools"] + f[k]["messages"]; eq(round(s("mend.py") / s("nothing set") * 16), 1, "one sixteenth"); eq(round(s("nothing set") / s("mend.py"), 1), 16.5, "16.5 times")
eq(J("front")["nothing set"]["system"], ["You are a Claude agent, built on Anthropic's Claude Agent SDK."], "sentence"); has("You are a Claude agent, built on Anthropic's Claude Agent SDK.", "sentence")
eq(F["order"], {"calls": 7, "hook": 6, "callback": 2}, "order"); eq([len(F["saved_watch"]), all(x[0] for x in F["saved_watch"])], [20, True], "20 notes"); eq([90 < x[1] < 110 for x in F["saved_watch"]], [True] * 20, "a tenth of a second"); eq(max(F["memory_MiB"]), 142, "memory"); has("142 MB", "memory")
sv = json.dumps(J("saved")); q = "[Tool call interrupted: the session ended before this call's result was recorded, so its outcome is unknown. Check whether it took effect before relying on it or running it again.]"; eq(sv.count(q) >= 4, True, "resumed text"); has(q, "resumed text")
eq(J("own")["changed"], True, "own.py"); eq([J("checked")["printed"], J("checked")["never"]["printed"], J("checked")["never"]["replies"]], ["tests pass, sent back 1 times\n", "still failing: a person must look\n", 3], "checked.py"); eq(F["total"]["sessions"], 12, "12 runs")
a, b = J("mend1")["end"]["result"].replace("`", ""), J("bare1")["end"]["result"].replace("`", "")
for t, src in ((a, a), ("I couldn't apply the fix: the edit to kiosk/money.py was blocked because write permission for that file hasn't been granted, so the file is unchanged.", b), ("Reached maximum number of turns (2)", F["turns1"]["raised"]), ("you haven't granted it yet.", json.dumps(J("bare1")))): has(t.strip(), "quote"); eq(t in src, True, "said: " + t[:50])
M = J("modes"); X = J("more")   # the walked call, and the tests of fix round 1
eq([[M[k][x] for x in ("hook_told", "refused", "money_changed")] for k in ("program B", "acceptEdits", "Edit allowed, dontAsk", "Edit not allowed, dontAsk")], [[True, True, False], [True, False, True], [True, False, True], [True, True, False]], "the four walks")
eq([M[k]["refused"] for k in ("read in the folder, dontAsk", "Bash that only reads, dontAsk", "read outside, dontAsk", "read outside, Read allowed, dontAsk")], [False, False, True, False], "calls that need no yes")
eq([M[k]["hook_told"] for k in ("rule Edit(/tests/**)", "rule Read(/tests/**)", "old text not in the file", "rule Bash(echo *)")], [False, False, False, True], "refusals before the hook"); eq([v["refused"] for k, v in M.items() if k.startswith(("rule", "old"))], [True] * 4, "refused")
q = X["max_turns=2, three questions of two replies each"]; eq([[e[0] for e in q["ends"]], q["requests"]], [["success"] * 3, 6], "the limit begins again"); q = X["max_budget_usd=0.01, three questions"]; eq([[e[0] for e in q["ends"]], q["requests"]], [["success"] + ["error_max_budget_usd"] * 2, 4], "one budget"); eq(X["the request fails (400)"]["ends"][0][:2], ["success", True], "failed request")
e = X["killed right after the first call, model answers at once"]; eq([len(e), all(x["sent"] and "call-started" in x["in_the_file"] and "assistant" not in x["in_the_file"] and x["resume"] == [1, True] for x in e)], [5, True], "early kill")
eq([J("checked")["tests_removed"]["printed"], J("checked")["limit"]["printed"], J("checked")["limit"]["replies"]], ["still failing: a person must look\n"] * 2 + [1], "checked.py keeps its tests, stops at a limit"); eq([F[k]["is_error"] for k in ("money1", "money2")] + ["text: Fixed" in json.dumps(J(k)) for k in ("money1", "money2")], [True] * 4, "money")
N = J("number"); eq([[k["seconds_after_sending"], k["seconds_for_a_reply"], k["number_saved"] and k["is_the_file"] and k["sent"], k["resumed"], k["call_shown"]] for k in N["kills"]], [["1", 0, True, True, True]] * 2 + [["0", 0, True, False, False]] * 2 + [["0", 1, True, True, True]] * 3, "the number, and the moment of the kill"); has("7 of 7", "lost"); has("2 of 2", "resumed")
eq([bool(N[k]["raised"]) for k in ("mend.py, the request fails", "mend.py, max_turns=2", "checked.py, the request fails", "checked.py, max_turns=2")], [True, True, False, False], "exceptions"); eq(N["mend.py, the request fails"]["printed"].startswith("success API Error"), True, "success, though the request failed")
eq([M[f"the line: {k}"]["refused"] for k in ("money.py", "tests", "outside")], [False, True, True], "the whole line of section 4"); has('allowed_tools=["Edit(/**)"]', "the line")
for n in ("own.py", "mend.py", "kiosk_tools.py", "checked.py"): has((S / "run16" / n).read_text().strip(), "printed code " + n)
print("problems", bad); sys.exit(bool(bad))
