"""The numbers in the text against the kept runs; the quoted texts against the kept records. usage: python3 -B src/check_numbers.py (exit 1 on a problem)"""
import html, json, pathlib, re, sys
S = pathlib.Path(__file__).resolve().parent; J = lambda n: json.loads((S / "runs" / n).read_text())
page = (S.parent / "index.html").read_text(); body = re.sub(r"<script.*?</script>|<style.*?</style>", " ", page, flags=re.S)
flat = lambda t: re.sub(r"\s+", " ", t); T = flat(html.unescape(re.sub(r"<[^>]+>", "", body))); X, O, U = J("example.json"), J("out_test.json"), J("first_summaries_unchanged.json"); bad = 0; n = lambda v: f"{v:,}"
def has(t, why):
    global bad
    if flat(str(t)).strip() not in T: bad += 1; print("NOT ON THE PAGE", why, "|", str(t)[:120])
def eq(a, b, why):
    global bad
    if a != b: bad += 1; print("DIFFERS", why, a, b)
A, B, Q, C = O["all"], O["branched"], O["rules"], O["compared"]
eq(Q["tries"], 230, "tries of the rules run"); eq({k: v["tries"] for k, v in A.items()}, {k: 230 for k in A}, "tries of each way")
for k, name in (("nothing", "nothing done (the try ends at 8,000 tokens)"), ("drop", "old results left out"), ("compact", "compaction (a summary)"), ("notes", "notes (NOTES.md)"), ("fresh", "fresh start (with a list of the changes)"), ("large", "for comparison: large window (32,768 tokens)")): has(f"{name}{A[k]['passed']}{ {'nothing': 91, 'compact': 106}.get(k, '–')}{A[k]['tokens_in_all'] / 1e6:.1f}", "row " + k)
G = J("out_again.json"); Z = G["pairs"]
eq([G["solved_of_230"][k] for k in ("nothing 1", "nothing 2", "compaction 1", "compaction 2")], [93, 91, 108, 106], "both batches"); eq(Z["compaction 2 against nothing 2"]["p_tasks"] < .05 and Z["compaction 2 against nothing 2"]["gap"] == 15 == Z["compaction 1 against nothing 1"]["gap"], True, "the control confirms, 15 both times"); has("It is ahead by 15 both times, and chance gives so much in only 1.7 of 100 cases", "control"); eq(round(100 * Z["compaction 2 against nothing 2"]["p_tasks"], 1), 1.7, "p of the second pair"); F = J("out_after_false.json")["reports a change"]; eq([F[k] for k in ("tries", "says_it_is_missing", "edited_after", "solved", "nothing_solved")], [25, 7, 22, 9, 5], "after a false summary"); has("in 7 of the 25 tries. But in 22 of the 25", "false summary"); has("9 of the 25 were solved; of the same tries, ended at 8,000 tokens, 5.", "false summary solved"); eq([Z["nothing 2 against nothing 1"]["gap"], Z["compaction 2 against compaction 1"]["gap"]], [-2, -2], "equal batches 2 apart"); eq(round(100 * (1 - A["early"]["tokens_in_all"] / A["compact"]["tokens_in_all"])), 13, "early reads 13% less")
for t, k in (("never; the try ends at 8,000", "nothing"), ("at 6,000 tokens", "compact"), ("at 4,000 tokens", "early")): has(f"{t}{A[k]['passed']}{ {'nothing': 0, 'compact': 444, 'early': 734}[k]}{A[k]['tokens_in_all'] / 1e6:.1f}", "when " + k)
has("A way that ran once gets no verdict, however large its gap.", "the rule"); has("It is not shown to be better than the other ways.", "what is shown"); eq(A["fresh"]["passed"] <= A["nothing"]["passed"], True, "fresh: no gain")
for k in ("drop", "notes", "fresh"): lo, hi = C[k + " minus nothing"]["range"]; eq(lo < 0 < hi, True, "range contains 0: " + k)
lo, hi = C["drop minus compact"]["range"]; eq(lo < 0 < hi, True, "drop against compact: cannot tell"); eq(C["compact minus nothing"]["range"][0] > 0, True, "compaction helps"); eq(C["early minus compact"]["range"][1] < 0, True, "early is worse")
eq([B["fresh"]["tries"], B["fresh"]["why"]["too many calls"], O["again"]["fresh"]["tries"]], [130, 88, 129], "fresh: 130, 88, all but one"); has(f"88 ended at the limit of 30 calls; with compaction {B['compact']['why']['too many calls']} of the 130", "limit of calls"); eq(O["reached_8000"], 104, "reached 8,000")
eq([U["count"], U["claims"]], [47, 25], "unchanged projects"); eq(sum(bool(t["claims_a_change"]) for t in U["tries"]), 25, "claims counted")
has(f"only named{Q['named']}{Q['opened_named']}", "rules, named"); has(f"whole in the standing text{Q['inside']}{Q['opened_inside']}", "rules, inside"); has(f"in {Q['opened_named']} of 230 tries the model opened the file, in {230 - Q['opened_named']} it never did", "not opened")
lo, hi = Q["range"]; eq(lo < 0 < hi, True, "rules: cannot tell")
W = X["ways"]; R = {k: W[k]["rooms"][0] for k in W}
for t in (n(X["before_tokens"]), n(R["drop"]["after"]), n(R["compact"]["after"]), n(R["fresh"]["after"]), n(R["notes"]["before"]), n(R["notes"]["after"]), n(X["small"]["prompt"])): has(t, "tokens of the example")
eq({k: (W[k]["passed"], W[k]["calls"]) for k in W}, {"drop": (True, 18), "compact": (True, 23), "fresh": (False, 30), "notes": (True, 26)}, "ends of the example"); has(X["text"], "the task")
has(R["notes"]["notes"].strip().removeprefix("- "), "the note"); has(f"{X['rules']['chars']:,} characters", "RULES.md"); eq(X["rules"]["tokens"], 290, "RULES.md in tokens")
long = (S / "runs/long.py").read_text()
for t in ("When it is almost full, your older messages are deleted. Only your notes stay.", "Your window is more than half full. Before you go on, write your notes with the tool note", "All messages after the task will now be deleted. Only your summary will stay.", "Someone has already worked on this task and had to stop."): eq(t in long, True, "quoted from long.py: " + t); has(t, "quote")
print("problems", bad); sys.exit(bool(bad))
