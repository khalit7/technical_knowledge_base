"""The numbers in the text against the kept runs. usage: python3 -B src/check_numbers.py (exit 1 on a problem)"""
import html, json, pathlib, re, sys
S = pathlib.Path(__file__).resolve().parent; J = lambda n: json.loads((S / "runs" / n).read_text())
page = (S.parent / "index.html").read_text(); body = re.sub(r"<script.*?</script>|<style.*?</style>", " ", page, flags=re.S); T = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", body)))
X, P, Z, E = J("out_test.json"), J("out_practice.json"), J("sizes.json"), J("examples.json"); W = X["world"]; bad = 0
def has(t, why):
    global bad
    if re.sub(r"\s+", " ", t) not in T: bad += 1; print("NOT ON THE PAGE", why, "|", t)
def eq(a, b, why):
    global bad
    if a != b: bad += 1; print("DIFFERS", why, a, b)
r0 = lambda x: int(abs(x) + .5) * (1 if x >= 0 else -1)
eq([W["solved"], W["of"], W["counts"]["no such tool"], W["counts"]["no such file"], W["middle"]["calls"], W["middle"]["replies"], int(W["middle"]["tokens_in"]), W["counts"]["tries with a call to a missing tool"]], [108, 230, 141, 178, 16, 16, 60836, 120], "plain finch")
eq(sum(v for k, v in W["missing_tools"].items() if k.startswith("list")), 139, "names that list files"); has("139 of them", "139")
L = X["plain"]
for k in ("list_a", "part", "full", "shell"):
    a = X[k]["against plain"]; eq(a["range"][0] <= 0 <= a["range"][1] and abs(a["points"]) < 10, True, "the text says cannot tell: " + k); eq(abs(X[k]["against world"]["points"]) < 10, True, "also against the first run: " + k)
eq(max(X, key=lambda k: X[k]["solved"]), "full", "full descriptions solved the most on the test tasks"); eq(min(P, key=lambda k: P[k]["solved"]), "full", "and the fewest on the practice tasks")
eq(sum(r[0] for r in L["by_kind"].values()), L["solved"], "kinds add up"); eq([L["of"], X["part"]["of"]], [230, 230], "tries")
J2 = E["journal_part"]; eq([[J2["4"]["passed"], J1x["passed"]] for J1x in [E["journal_whole"]["1"]]], [[True, False]], "the two tries shown"); eq([sum(bool(t["passed"]) for t in E[k].values()) for k in ("journal_whole", "journal_part")], [1, 1], "one of five in each"); eq([J2["3"]["why"], {c["args"].get("path") for c in J2["3"]["calls"]}, len(J2["3"]["calls"])], ["window full", {"data/journal.log"}, 8], "eight small steps")
eq([P["list_a"]["counts"]["errors"], P["list_b"]["counts"]["errors"], P["list_b"]["solved"], P["list_a"]["solved"]], [18, 27, 42, 38], "the choice of the listing tool"); has("18 against 27", "choice"); has("42 against 38", "choice")
eq([Z["plain three"], Z["no tools"], Z["plus list_files"] - Z["plain three"], Z["full"], Z["full, and 20 made-up tools"], Z["only run_command"], Z["bare"]], [595, 119, 54, 850, 4069, 395, 493], "sizes"); eq([16 * 54, 4069 - 850, 16 * 3219], [864, 3219, 51504], "sums"); has("51,504", "sum"); has("864 tokens", "sum")
J1 = E["journal_whole"]; eq([[J1[n]["why"], len(J1[n]["calls"])] for n in "123"], [["window full", 2]] * 3, "three tries fill the window"); eq(J1["1"]["calls"][0]["end"].endswith("[cut here: 9388 more characters]"), True, "the cut")
has("27 of 69", "errors after errors, plain"); has("3 of 39", "errors after errors, helpful"); has("only 37 of 50 tries were solved, against 43", "solved"); eq([P[k]["solved"] for k in ("helpful", "plain", "terse")], [37, 43, 43], "solved, practice"); eq([r0(v) for v in P["helpful"]["against plain"]["range"]], [-22, -2], "range, helpful")
eq([X[k]["solved"] for k in ("world", "plain")], [108, 103], "two plain batches"); five = json.loads((S / "../../errors_and_checking/src/runs/out.json").read_text()); eq(five["all"]["plain"]["solved"] if "plain" in five.get("all", {}) else re.search(r'"solved": (88)', json.dumps(five)) and 88, 88, "third plain batch, lesson 5")
eq(16961 + 28 + (16961 - 629 - 28), 33293, "the third request of the journal task"); eq([J1["1"]["calls"][1]["tokens_in"], J1["1"]["calls"][0]["tokens_in"]], [16961, 629], "journal"); has("33,293", "journal"); eq([L["counts"].get("refused edits with line numbers in old", 0), X["part"]["counts"]["refused edits with line numbers in old"]], [0, 14], "line numbers copied")
eq([re.sub(r"[s-]", "", "KM 12-345").upper(), re.sub(r"[\s\-]", "", "KM 12-345").upper()], ["KM 12345", "KM12345"], "the two patterns")
for k in ("list_a", "part", "full", "shell"): a = X[k]["against plain"]; has(f'{r0(a["points"]):+d} ({r0(a["range"][0]):+d} to {r0(a["range"][1]):+d})'.replace("-", "−").replace("+0", "0"), "A3 " + k)
FR = json.loads((S / "runs/out_fresh.json").read_text()); fa = FR["full"]["against plain"]; OV = json.loads((S / "runs/out_overlap.json").read_text())
has(f'Now it is {FR["full"]["solved"]} against {FR["plain"]["solved"]} of 230', "fresh run"); eq([fa["range"][0] < 0 < fa["range"][1], FR["full"]["of"], FR["plain"]["of"], OV["runs"]], [True, 230, 230, 230], "fresh run: range contains 0, complete"); eq(FR["full"]["counts"]["no such tool"] < FR["plain"]["counts"]["no such tool"] / 2, True, "fresh run: missing tools"); has(f'{OV["equal"]} of our 230 plain tries are word for word', "fresh run, limit")
Q = J("out_spread.json"); t = Q["test"]; eq([t[k]["solved"] for k in ("first run", "again", "lesson 5", "fresh")], [108, 103, 88, 98], "four plain batches"); eq([f'{t[k]["tokens read"] / 1e6:.1f}' for k in ("first run", "again", "lesson 5", "fresh")], ["25.2", "28.9", "25.8", "26.2"], "tokens of the plain batches"); eq([round(100 * (Q["test, largest tokens over smallest"] - 1)), round(Q["expected, 230 tries"]["points"]), round(Q["expected, 230 tries"]["tokens, percent"]), round(Q["expected, 50 tries"]["tokens, percent"]), Q["fresh tries equal to lesson 5's"]], [15, 6, 16, 35, 32], "spread"); eq([Q["practice"][k]["solved"] for k in ("lesson 3", "lesson 5")], [43, 35], "plain, practice tasks"); has("43 of 50 tries once and 35 another time", "practice"); has("108, 103, 98, 94 and 88 of 230", "five batches")
eq([max(abs(X[k]["against plain"]["points"]) for k in ("list_a", "part", "full", "shell")) <= 9, min(X[k]["against plain"]["tokens_ratio"] for k in ("list_a", "part", "full", "shell")) > .85, X["shell"]["against plain"]["tokens_ratio"] < 1.15], [True] * 3, "the rule: 9 points, 15 percent")
eq([max(abs(X[k]["against world"]["points"]) for k in ("list_a", "part", "full", "shell")) <= 9, min(X[k]["against world"]["tokens_ratio"] for k in ("list_a", "part", "full", "shell")) > .85], [True] * 2, "none kept against the first run either")
JT = J("journal_tokens.json"); eq([JT["tokens"], JT["tokens of one character"] / JT["tokens"] > .9], [16287, True], "the journal's tokens")
print("problems", bad); sys.exit(bool(bad))
