"""The numbers in the lesson's text against the kept counts. usage: python3 -B src/check_numbers.py (exit 1 on a problem). The older page: check.py."""
import html, json, math, pathlib, re, sys
S = pathlib.Path(__file__).resolve().parent; J = lambda n: json.loads((S / "runs" / n).read_text()); bad = 0
raw = (S.parent / "index.html").read_text(); body = re.sub(r"<script.*?</script>|<style.*?</style>", " ", raw, flags=re.S); body = body[:body.index('id="tg-old"')]; T = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"</t[dh]>", " ", body))))
c, x, g, q = J("out_count.json"), J("extra.json"), J("out_groups.json"), J("out_graders.json"); n = lambda v: f"{v:,}"
def has(*ts):
    global bad
    for t in ts:
        if t not in T: bad += 1; print("NOT ON THE PAGE |", t)
def eq(a, b, why):
    global bad
    if a != b: bad += 1; print("DIFFERS", why, a, b)
k, al = c["tokens"], c["all tokens"]; tiny = x["tiny"]; mine = sum(p[1] for p in tiny["parts"] if p[0] == "model")
eq([tiny["whole"], mine, round(100 * mine / tiny["whole"])], [1314, 170, 13], "the short try"); has("It has 1,314 tokens", "170 tokens, or 13%")
eq([al, round(100 * k["model"] / al), round(100 * k["results"] / al)], [2375350, 29, 62], "shares"); eq(["%.1f" % (100 * v) for v in c["share in a try, middle, least, most"]], ["28.0", "0.2", "82.0"], "in a try"); has("the model wrote 29% of the tokens; 62% are results, and the other 9% the standing text", "the middle try has 28%, the lowest 0.2% and the highest 82%", "2,375,350 tokens")
eq([c["replies"], c["prompts whose length differs from the server's"], len(c["replies whose length differs"])], [3982, 0, 10], "replies"); eq(all(b > a for *_, a, b in c["replies whose length differs"]), True, "never fewer")
eq([q["pass"], c["solved"], c["clean"], c["tasks with a clean try"], c["unsolved, project's own tests pass"]], [{"as left": 203, "own": 188, "hidden": 108}, 108, 42, 18, 80], "sieves"); has("188 tries are left", "80 of the 188", "from only 18 of the 46 tasks")
eq(c["why not clean"], {"a call was refused": 61, "an edit was refused": 8, "did not end by itself": 7, "changed a test unasked": 3}, "not clean"); eq([c["solved, model tokens"], c["clean, model tokens"]], [222628, 64797], "tokens to learn from")
G = c["tasks by solved tries of five"]; eq([G["0"], G["5"], g["hidden"]["groups all equal"]], [15, 10, 25], "groups"); has("15 tasks were never solved and 10 always", "In 25 of our 46 groups")
eq([[g[a]["rewarded"], g[a]["rewarded and not solved"]] for a in ("left", "own", "hidden")], [[203, 95], [188, 80], [108, 0]], "judges"); eq(q["untouched projects"], {"of": 46, "as left": 34, "own": 28, "hidden": 0}, "untouched"); has("the first in 34 of the 46 tasks, the second in 28", "16 tries changed nothing at all, and 14 of these pass")
eq([g[a]["grid"]["new-postcard"] for a in ("left", "own", "hidden")], [[1] * 5, [0, 1, 0, 0, 1], [0, 1, 0, 0, 1]], "postcard"); eq([q["same end"], q["same score"], q["nothing changed"]["tries"], q["nothing changed"]["own"], len(q["as left passes, own does not"]), len(q["own passes, as left does not"])], [230, 230, 16, 14, 20, 5], "replay")
w = g["one token more"][0]; eq([w["reply"], w["counted by the server"], len(w["written again"]), len(w["ways with one token more"])], ["closing-time_3 1", 28, 26, 24], "RULES.md (28 with the end mark)"); eq([a["counted by the server"] for a in g["one token more"][:3]], [28] * 3, "three times the same")
I = J("out_ids.json"); R = next(r for r in I["rows"] if (r["task"], r["run"], r["reply"]) == ("one-day-week", 1, 1)); L = R["at the place"][0]
eq([I["replies"], I["other tokens"], I["of these same number"], I["tries with one"], I["whole tries"], I["same text as recorded"], I["prompts as counted"], I["decode to the text"]], [3982, 17, 9, 15, 230, 3076, 3982, 3982], "tokens drawn"); eq([R["drawn"], R["again"], R["same text as recorded"], R["where"][0][0], R["where"][0][2], round(100 * math.exp(L[0][0])), round(100 * math.exp(L[1][0]))], [27, 26, True, ["R", "ULE"], ["RULE"], 10, 39], "RULES.md"); has("17 of the 3,982 new replies, spread over 15 of the 230 tries", "In 9 of the 17", "its likelihood, 39%", "only 10% likely", "3,076 came out word for word")
eq(x["message in the middle"]["gone from the past"], 16, "template"); eq(x["message in the middle"]["replies"], 4, "replies"); has("16 tokens fewer")
eq([round(5016 / 6457, 2) < 1, round(40.2 - 33.4, 1), 64 * 8, round(26.4 - 3.8, 1)], [True, 6.8, 512, 22.6], "published, worked out")
D = json.JSONDecoder().raw_decode(raw, raw.index("window.TG=") + 10)[0]; eq([s[0] for s in D["sieve"]], [230, 188, 108, 42], "figure"); eq(["".join(t[0] for t in a) for a in D["cuts"]], [w["text"]] * 2, "cuts give the text"); eq([len(a) for a in D["cuts"]], [27, 26], "cuts"); eq({a: D["grid"][a] for a in D["grid"]}, {a: g[a]["grid"] for a in D["grid"]}, "grid")
E = J("out_expert.json"); eq([E["clean with any error"], E["clean with an error other than failing tests"], E["80 by ending"]["finished"], sum(E["80 by ending"].values()), E["the 28"], E["the 18"]], [23, 13, 42, 80, {"tries": 140, "paid": 122, "paid and solved": 51}, {"tries": 90, "paid": 66, "paid and solved": 57}], "asked by the review"); has("42 ended by themselves", "it pays 66 tries, and 57", "66 solved tries (108 less 42)"); eq(round(100 * math.exp(L[0][1])), 91, "ULE")
F = J("out_expert2.json"); eq([F["first judge pays"], F["second judge pays"], len(F["a test taken out"]), len(F["extra tests came with the task"]), F["taken out: first pays, second not"], F["extra: second pays, first not"], F["one-day-week solved"], F["postcard, first and second judge"]], [34, 28, 10, 4, True, True, [1, 0, 1, 1, 1], [[1, 0], [1, 1], [1, 0], [1, 0], [1, 1]]], "round 2"); has("28 + 10 - 4", "The second pays only the two right ones", "1 less 0.8: +0.2")
import statistics as st; sd = st.stdev([0, 1, 0, 0, 1]); eq([round(sd, 2), round(.6 / sd, 2), round(-.4 / sd, 2)], [.55, 1.1, -.73], "spread"); has("+1.10 and -0.73")
print("problems", bad); sys.exit(bool(bad))
