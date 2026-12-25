"""The numbers in the text against the kept runs; the printed code against the file that ran. usage: python3 -B src/check_numbers.py (exit 1 on a problem)"""
import html, json, pathlib, re, sys
S = pathlib.Path(__file__).resolve().parent; J = lambda n: json.loads((S / "runs" / n).read_text())
body = re.sub(r"<script.*?</script>|<style.*?</style>", " ", (S.parent / "index.html").read_text(), flags=re.S); T = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", body)))
o, x, z, bad = J("out.json"), J("examples.json"), J("out2.json"), 0; b, L, Y, A, K, E, F = o["begin"], o["look"], o["say"], o["all"], o["kept"], o["errors in the beginning"], o["first"]
def has(t, why):
    global bad
    if re.sub(r"\s+", " ", t) not in T: bad += 1; print("NOT ON THE PAGE", why, "|", t)
def eq(a, w, why):
    global bad
    if a != w: bad += 1; print("DIFFERS", why, a, w)
half = lambda v: int(abs(v) + .5) * (1 if v >= 0 else -1); rng = lambda d: [half(d["points"]), *map(half, d["range"])]
has((S / "run/checked_work.py").read_text().rstrip(), "code"); has(x["bill"], "the bill's reply")
eq([b["done"], b["done and wrong"], b["done and solved"], b["solved"], b["tries"]], [158, 77, 81, 88, 230], "begin"); has("77 of these 158 were wrong", "wrong")
eq([E["errors"], E["calls"], E["same call next"] if "same call next" in E else E["the same call next"], E["tries with an error"], E["errors with a next call"], E["no such tool"], E["edit does not fit"]], [359, 3988, 2, 155, 355, 133, 20], "errors"); has("359 of 3,988 tool calls", "errors")
eq([E["done, ran the project's tests"], E["done, saw a failing test on the way"], E["done and wrong, ran the project's tests"]], [137, 57, 69], "ran the tests")
eq([L["refused, with a next call"], L["next call exactly the same"], Y["refused, with a next call"], Y["next call exactly the same"], L["reviews with 3 or more in a row"], Y["reviews with 3 or more in a row"], L["solved, all tries"], Y["solved, all tries"], x["stuck"]["times"]], [299, 213, 371, 182, 20, 21, 99, 98, 19], "refusals"); eq(rng(o["say against look"])[1:], [-2, 1], "say against look")
has("after 213 of 299 refusals that were followed by a call (208 of the 213 in the 20 stuck reviews), and with the other refusal after 182 of 371 (177 in 21 stuck reviews)", "refusals"); has("21 and not 20, and nearly as many tries were solved, 98 and not 99", "other wording")
eq([[z[w][k] for k in ("refusals", "stuck reviews", "in stuck, same", "outside, same", "outside, followed")] for w in ("look", "say")], [[349, 20, 208, 5, 46], [436, 21, 177, 5, 120]], "stuck reviews"); eq([z["look"]["opened a file"], z["look"]["repaired, finished"], z["errors are not"]["commands that ran and failed"], z["failing test not in the copy"]], [94, 6, 452, [22, 24]], "second count")
eq(z["wrong done after three"], {"still done, wrong": 62, "solved": 7, "stopped at a limit": 8}, "the 77 afterwards"); eq([len(z["the ten"]["repaired"]), len(z["the other"]["repaired"]), z["the ten"]["tries"], z["the other"]["tries"]], [6, 1, 50, 180], "ten and 36"); eq([z["the ten"]["solved at most 0..3"][i] + z["the other"]["solved at most 0..3"][i] for i in range(4)], [s["solved"] for s in A["steps"]], "split adds up"); eq([F["done and wrong"], F["done"]], [55, 143], "test first, wrong")
eq([K["sent back"], K["repaired"], o["own"]["sent back"]], [4, [], 3], "project's tests"); has("sent back just 4 of the 158", "kept")
for n, s, name in zip(range(4), A["steps"], ("never", "once", "twice", "three times")): has(f"{name}{z['the ten']['solved at most 0..3'][n]}{z['the other']['solved at most 0..3'][n]}", "row " + name)
eq(rng(A["steps"][3]["against 0"]), [3, 1, 6], "all, gain"); eq(A["spoiled"], [], "spoiled by sending back"); eq(sorted(int(r.split(":")[1]) for r in A["repaired"]), [1] * 5 + [2, 3], "rounds")
eq(o["same tests failing twice in a row"], {"tries": 8, "solved in the end": 2}, "same failure twice"); w = o["the 77 by who can tell"]; eq([w["the project's own tests"], w["only the 46"], w["only the hidden test"], w["kept fails but 46 pass"]], [4, 20, 53, 0], "who can tell")
g = A["ends of those sent back"]; eq([sum(v for k, v in g.items() if "'tests pass'" in k), sum(v for k, v in g.items() if "'solved'" in k), sum(v for k, v in g.items() if "finished" not in k), g["('finished', 'not solved', 'tests fail')"], sum(g.values())], [14, 7, 8, 2, 24], "ends of the 24")
eq([len(L["repaired"]), len(L["spoiled"]), L["wrong, nothing changed"], L["right, changed"], L["repaired, a new file was opened"], b["done"] - L["done after"], L["wrong after, says done"]], [12, 1, 37, 7, 1, 45, 39], "look"); eq(rng(L["against 0"]), [5, 2, 8], "look, gain"); eq(rng(L["against all46 x3"]), [2, -1, 5], "look against tests")
eq(half(100 * L["tokens in, sum"] / L["tokens in, sum, before"]) - 100, 20, "a fifth more tokens"); q = o["wrong at done: red in the 46, repaired by the review"]; eq([q["(True, True)"], q["(False, True)"], q["(True, True)"] + q["(True, False)"]], [5, 7, 24], "who catches what")
eq(L["ended"], {"finished": 113, "too many calls": 27, "cut off": 17, "window full": 1}, "reviews' ends"); eq(b["existing tests altered, tries"], 10, "tests altered"); eq(x["changed"]["sent"], 3, "changed test, messages")
r = o["start again (looked at)"][3]; eq([half(r["solved of 230, expected"]), round(r["tokens in, sum, expected"] / 1e6, 1)], [94, 29.4], "start again")
for k, v in x["first_check"]: has(v, "section 6: " + k)
print("problems", bad); sys.exit(bool(bad))
