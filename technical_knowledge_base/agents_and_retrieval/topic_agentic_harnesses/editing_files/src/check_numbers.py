"""The numbers in the text against the kept runs; the printed code and output against the files. usage: python3 -B src/check_numbers.py (exit 1 on a problem)"""
import html, json, pathlib, random, re, sys
S = pathlib.Path(__file__).resolve().parent; J = lambda n: json.loads((S / "runs" / n).read_text()); bad = 0
page = (S.parent / "index.html").read_text(); body = re.sub(r"<script.*?</script>|<style.*?</style>", " ", page, flags=re.S); T = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"</t[dh]>", " ", body))))
A, B, C, G, X, Q, Z, E = J("out_a_test.json"), J("out_b.json"), J("out_c_count.json"), J("out_replay_patch_b.json"), J("out_after.json"), J("out_silent_sed.json"), J("out_replay_exact.json"), J("examples.json")
r = lambda x: int(abs(x) + .5) * (1 if x >= 0 else -1)
def has(t):
    global bad
    if re.sub(r"\s+", " ", str(t)) not in T: bad += 1; print("NOT ON THE PAGE |", str(t)[:120])
def eq(a, b, why):
    global bad
    if a != b: bad += 1; print("DIFFERS", why, a, b)
for f in ("run/edit_core.py", "run/edit_file.py", "run/try_it.py", "runs/try_it_out.txt"): has((S / f).read_text().strip())
F = ("whole", "exact", "patch", "shell"); K = J("out_cost.json"); eq([K[f]["changes"] for f in F], [468, 538, 404, 440], "changes that went in")
eq([A[f]["solved"] for f in F], [119, 103, 79, 108], "solved"); eq([A[f + "_check"]["solved"] for f in F], [104, 102, 87, 106], "solved with check"); eq({A[a]["runs"] for a in A if a != "compared"}, {230}, "runs")
for n, f in (("whole file", "whole"), ("old and new text", "exact"), ("patch", "patch")): has(f"{n} {A[f]['solved']} {A[f]['refused']} of {A[f]['asked']} {r(K[f]['tokens per change']):,}")
has(f"commands only {A['shell']['solved']} nothing refuses {r(K['shell']['tokens per change'])}")
c = {(x["a"], x["b"]): [r(x["points"]), *map(r, x["range"])] for x in A["compared"]}
eq(c[("patch", "exact")], [-10, -17, -5], "patch"); eq(c[("whole", "exact")], [7, 0, 15], "whole"); eq(c[("shell", "exact")], [2, -5, 9], "shell"); eq(c[("whole_check", "whole")], [-7, -12, -2], "whole check")
eq([A["patch"]["accepted"], A["patch"]["changed by a command"]], [58, 351], "patch, around the tool"); eq([A["exact"]["accepted"], A["exact"]["breaks by tool"]], [550, 4], "exact breaks"); eq(sum(A[f]["runs_with_break"] for f in F), 35, "tries with a break"); eq(A["whole_check"]["runs_with_break"], 4, "the check spoke")
eq(X["check_all"][:2] + [r(v) for v in X["check_all"][2:]], [399, 409, -1, -3, 1], "all with check"); eq({k: [r(x) for x in v] for k, v in X["both_minus_exact"].items()}, {"whole": [4, -1, 9], "patch": [-8, -14, -3], "shell": [2, -4, 8]}, "both rounds")
eq(A["patch"]["reasons"], {"counts in the header wrong": 677, "wrong arguments": 18, "form of the patch": 8, "old text not there": 38}, "reasons"); eq([A["patch"]["patch_starts"][k] for k in ("hunks", "wrong_start")], [59, 43], "starts")
eq([sum(X["breaks"][f + k]["never"] for f in F) for k in ("", "_check")], [5, 6], "never readable")
eq([C["cases"], C["bare"]["accepted"], C["count"]["accepted"], C["shown"]["accepted"], C["shown"]["replies"]], [16, 1, 1, 26, 80], "run C"); eq([r(x) for x in C["shown - bare"]], [31, 14, 51], "run C range")
eq([Q["sed -i on a project file"], Q["changed nothing, exit code 0"]], [86, 11], "sed"); z = [x for x in Z if x["times"] == 0]; eq([len(z), sum("after" in x for x in z), sum(x.get("reads") is True for x in z)], [32, 3, 2], "forgiving")
eq([len(G), *[sum(x[k]["ok"] for x in G) for k in ("git", "recount", "gnu")], sum(x["gnu"]["ok"] and x["gnu"]["works"] for x in G)], [79, 3, 10, 48, 42], "patches replayed")
eq(sorted(l for n in (45, 139, 296, 536) for l in B[f"whole {n}"]["lost_lines"]), [46, 95, 492], "lost lines"); eq(E["lost"]["works"], True, "lost file, right repair")
for t in ("patch 10 fewer (5 to 17 fewer), whole file 7 more (0 to 15), commands 2 more (5 fewer to 9 more)", "patch 7 fewer (15 fewer to 2 more)", "8 fewer (3 to 14)", "(14 to 51)", "1 fewer (3 fewer to 1 more)", "7 fewer (2 to 12)", "26 of 80", "11 changed nothing", "399 of 920", "351 of its 404", "35 of 920"): has(t)
d = [x - y for x, y in zip(*[J("per_task_check.json")[k] for k in ("patch", "exact")])]; q = random.Random(0); s = sorted(sum(q.choices(d, k=len(d))) / len(d) for _ in range(10000)); eq([r(100 * sum(d) / len(d)), r(100 * s[250]), r(100 * s[9750])], [-7, -15, 2], "patch, second round")
eq(len({(x["task"], x["run"], x["old"], x["new"]) for x in z}), 29, "different refused calls"); eq(len({(x["task"], x["run"], x["old"]) for x in z if "after" in x}), 2, "different damaging calls")
eq([K["patch"]["tool changes"], A["patch"]["accepted, nothing changed"], sum(x["recount"]["ok"] for x in G)], [53, 5, 10], "patches that changed something"); eq([A["exact"]["reasons"], A["exact"]["refused"]], [{"old text not there": 15, "found more than once": 1, "wrong arguments": 1}, 17], "refused calls")
eq((S / "runs/out_spaces_right.txt").read_text().split("\n")[1], "with 8 spaces: {0: 1, 1: 1, 2: 1, 3: 1, 4: 1, 5: 1} | tests: FAILED (failures=1)", "the new text at the right depth")
print("problems", bad); sys.exit(bool(bad))
