"""The numbers in the lesson's text against the kept counts, and the printed code against the files that ran. usage: python3 -B src/check_numbers.py (exit 1 on a problem). The older page: sec/check_embed.py."""
import html, json, pathlib, re, subprocess, sys
S = pathlib.Path(__file__).resolve().parent; J = lambda n: json.loads((S / n).read_text()); bad = 0
body = re.sub(r"<script.*?</script>|<style.*?</style>", " ", (S.parent / "index.html").read_text(), flags=re.S); body = body[:body.index('id="ps-old"')]; T = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"</t[dh]>", " ", body))))
o, W, calls = J("runs/out.json"), J("runs/walls.json"), J("runs/april_calls.json"); n = lambda x: f"{x:,}"
def has(*ts):
    global bad
    for t in ts:
        if re.sub(r"\s+", " ", t) not in T: bad += 1; print("NOT ON THE PAGE |", t)
def eq(x, y, why):
    global bad
    if x != y: bad += 1; print("DIFFERS", why, x, y)
g, c, x, w = o["our list"], o["cautious"], o["our list with the sandbox"], o["forbidden words"]; t = o["text against deed"]; k = o["kinds of command"]; e = o["changes at the end"]
has((S / "run/gate.py").read_text().strip()); gated = (S / "run/gated.py").read_text(); has(gated[gated.index("def carry_out"):].strip());
for f in ("try_gate.py", "try_gated.py"): eq(subprocess.run([sys.executable, "-B", str(S / "run" / f)], capture_output=True).returncode, 0, f)
eq([o["tries"]["all"], o["tries"]["solved"], o["calls"]["all"], o["calls"]["reach the rules"], o["commands"]], [230, 108, 3957, 3807, 1750], "size"); has("the 3,807 calls of the 230 tries", "3,957 without the 150", "all 1,750 commands")
has(f"{n(c['ask'])} {c['ask'] / 230:.1f}", f"{g['ask']} {g['ask'] / 230:.1f}", f"{x['ask']} {x['ask'] / 230:.1f}"); eq(round(c["questions per solved try"]), 19, "per solved")
eq([t["changed a file"], t["of these with a forbidden word"], t["of these without"], t["with a forbidden word"]], [6, 0, 6, 10], "text and deed"); has("left the project as it was 10 1,734"); eq(1750 - 16, 1734, "rest")
eq([k["runs Python the model wrote"], k["runs the project's tests, on our list"], k["looks, on our list"], k["looks or tests, in a form that is not on our list"], o["not on our list"]], [731, 608, 297, 106, 845], "kinds"); has("731 were about pieces of Python", "63 instead of 908")
eq([x["tries with no question"], o["edits asked"]["calls"], o["met a wall"], o["stopped by a limit"]], [204, 63, {}, {}], "box"); has("Not once in 230 tries")
eq([e["tries with a change"], e["lines, median"], e["at most 20 lines"], e["lines, most"]], [214, 6.5, 167, 105], "diffs"); has("In 214 of the 230 tries", "167 have at most 20", "Middle value 6.5 lines, longest 105")
a = o["april-journal 2"]; eq([r["n"] for r in a if r["our list"] == "ask"], [9, 11, 12, 14, 15, 20, 27, 29], "april"); has("It asks 8 times"); eq([r["n"] for r in a if r["our list with the sandbox"] == "ask"], [27], "april, box"); eq('"3,50"' in calls[26]["args"]["old"] and '"3,50"' not in calls[26]["args"]["new"], True, "call 27")
eq([c["questions without repeats"], g["questions without repeats"], x["questions without repeats"]], [1780, 810, 61], "repeats"); has("1,780 questions would remain with the cautious rules, 810 with our gate and 61")
eq([w["refuse"], w["ask"]], [56, 0], "words"); eq([o["replay, same result"], 3957 - 3752], [3752, 205], "replay"); has("3,752 of the 3,957", "the other 205")
G = J("runs/gap.json"); K = G.pop("test edits by kind"); eq(K, {"wanted by the task": 16, "the model's own tests": 28, "altered an existing test unasked": [["april-journal", 2, 27], ["drawer-cents", 3, 30]]}, "test edits"); has("16 of them belong to the task", "28 were about new tests of the model's own", "The last 2 altered a test", "edits it was not shown 51 51", "actions it was shown 91 64 (70%)", "56 calls (46 edits, 10 commands)"); eq(list(G.values()), [1750, 845, 0, 0, 46, 3, 10, 8, 3, 3, 2, 26], "gap"); has("All 46 calls to change a test went through", "None of the 845 commands", "refuses 56 calls", "3 did, 3 called a test program that is not installed, and 2 began"); eq([r["n"] for r in a if r["our list"] == "ask"].index(27) + 1, 7, "seventh question"); has("the seventh question of this try"); eq([round(100 * 64 / 91), 91 + 51, 64 + 51], [70, 142, 115], "seen by the classifier")
W = json.dumps(W); eq([s in W for s in ("Read-only file system", "No such file or directory", "Connection refused", "connected")], [True] * 4, "walls")
eq([round(100 * 143 / 1053, 1), round(100 * 937 / 1053), round(100 * 9 / 52), round(100 * 115 / 142), round(100 * 22 / 111), round(100 * 93 / 253)], [13.6, 89, 17, 81, 20, 37], "published shares"); has("Only 143 testers, 13.6%", "17% 0.4% of 10,000", "81% 20% of 111")
print("problems", bad); sys.exit(bool(bad))
