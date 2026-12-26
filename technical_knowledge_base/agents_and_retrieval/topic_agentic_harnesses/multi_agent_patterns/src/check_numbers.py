"""The numbers and quotes in the lesson's text against runs/out.json and the kept records. usage: python3 -B src/check_numbers.py (exit 1 on a problem)"""
import html, json, pathlib, re, subprocess, sys
S = pathlib.Path(__file__).resolve().parent; O = json.loads((S / "runs/out.json").read_text()); a, b = O["batch 1"], O["batch 2"]; bad = 0
page = (S.parent / "index.html").read_text(); body = re.sub(r"<script.*?</script>|<style.*?</style>", " ", page, flags=re.S); T = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", body)))
rec = lambda n: json.loads((S / "runs/examples" / n).read_text()); r0 = lambda x: int(x + .5)
def has(t, why):
    global bad
    if re.sub(r"\s+", " ", t) not in T: bad += 1; print("NOT ON THE PAGE", why, "|", t)
def eq(x, y, why):
    global bad
    if x != y: bad += 1; print("DIFFERS", why, x, y)
# start and section 1
d = rec("two_day-sheet_37.json"); eq([d["half1"], d["half2"], d["both"], d["why"]], [True, True, "error", ["finished", "finished"]], "start"); eq("'dict' object has no attribute 'sales'" in d["check"]["both"], True, "error"); eq("figures.best_product_code" in d["code"]["b"] and "'best_seller'" in d["code"]["a"], True, "names")
w, x = a["write"], b["write"]; eq([w["two"]["fits"], w["agreed"]["fits"], w["one"]["fits"], x["two"]["fits"], x["agreed"]["fits"], x["one"]["fits"], x["fixed"]["fits"], w["two"]["of"]], [4, 16, 11, 6, 10, 9, 14, 40], "features")
eq([w[k][f] + x[k][f] for k in ("two", "agreed") for f in ("both_halves_right", "both_halves_right_and_fit")], [37, 8, 24, 18], "halves"); has("only 8 of these 37 worked together", "1"); has("it was 18 of 24", "1")
P = O["both batches"]; rg = lambda d: [round(d["points"])] + [int(v + (.5 if v >= 0 else -.5)) for v in d["range"]]
eq([rg(w["agreed minus two"]), rg(x["agreed minus two"]), rg(P["write"]["fits, agreed minus two"]), rg(P["read"]["split minus three tries joined"])], [[30, 10, 50], [10, -5, 25], [20, 6, 34], [-1, -13, 9]], "ranges")
eq([z[k]["both_halves_right"] for z in (w, x) for k in ("two", "agreed")], [23, 12, 14, 12], "halves by batch"); eq(sum(z["one"]["of"] - z["one"]["half2"] for z in (w, x)), 54, "second half of one agent"); has("fails alone and still works", "1")
eq(rg(a["review"]["right flagged, clean minus whole"]), [4, -4, 12], "right changes called wrong"); has("range goes from 4 fewer to 12 more", "6")
print(subprocess.run([sys.executable, "-B", str(S / "runs/test_check.py")], capture_output=True, text=True).stdout.strip().splitlines()[-1]); eq(len(json.loads((S / "runs/check2.json").read_text())), 280, "tries judged again"); p = rec("two_points-list_40.json"); eq("1475.00" in p["check"]["text"] and "1475, 1475" in p["check"]["value"], True, "cents")
# 3, 4
h = rec("helper_night-import_36.json"); eq(all(z in h["agents"][1]["messages"][-1]["content"] for z in ("0110", "1.70", "0207", "1.29", "0408", "10.50")), True, "report")
t = a["tasks"]; eq([t["plain"]["solved"], t["helper"]["solved"], t["helper"]["tries_with_a_helper"], t["plain"]["of"]], [96, 94, 200, 230], "helper"); has("in 200 of 230 tries", "4")
# 5
q = [z["read"] for z in (a, b)]; sm = lambda k, f: sum(z[k][f] for z in q if k in z); REP = "one, three tries joined"
for k in ("one", "split", "turns", REP): print(f"  {k}: {sm(k, 'found')}/{sm(k, 'of')} = {100 * sm(k, 'found') / sm(k, 'of'):.1f}%, sound {100 * sm(k, 'sound_named') / sm(k, 'sound_of'):.1f}%, written {[z[k].get('tokens out, mean') for z in q]}, read {[z[k].get('tokens in, mean') for z in q]}")
l = q[0]["lead"]; eq(r0(100 * l["found"] / l["of"]), 14, "lead"); eq((l["tokens in, mean"] + l["tokens out, mean"]) / (q[0]["one"]["tokens in, mean"] + q[0]["one"]["tokens out, mean"]) > 3, True, "three times"); eq(all(z["split"]["tokens out, mean"] / z["one"]["tokens out, mean"] > 2.8 for z in q), True, "wrote three times as much")
eq([sm("split", "of"), sm("split", "sound_of")], [432, 1224], "shares of"); eq([q[0]["split minus turns"]["points"] < 9, r0(q[1]["split minus turns"]["points"])], [True, 11], "level, then 11 ahead")
L = json.loads((S / "runs/hits_labels.json").read_text()); c = [sum(x["label"] == y for x in L) for y in ("right", "wrong", "unclear")]; eq([len(L), sum(c)], [60, 60], "labels"); has(f"It was right in {c[0]}, wrong in {c[1]} and unclear in {c[2]}", "5"); L2 = {x["no"]: x["label"] for x in json.loads((S / "runs/hits_labels_second.json").read_text())}; has(f"agreed in {sum(x['label'] == L2[x['no']] for x in L)} of 60 and counted {list(L2.values()).count('wrong')} wrong", "5"); has("24 right pairs instead of 37", "1")
z = [x["one, three tries joined"] for x in q]; k = q[1]["split"]; eq(all(abs((x["tokens in, mean"] + x["tokens out, mean"]) / (y["split"]["tokens in, mean"] + y["split"]["tokens out, mean"]) - 1) < .1 for x, y in zip(z, q)), True, "three times: equal tokens"); eq([round(y["split"]["tokens out, mean"] / y["one"]["tokens out, mean"], 1) for y in q], [3.0, 4.6], "written, by batch"); eq([[round(y[k]["tokens in, mean"] + y[k]["tokens out, mean"], -2) for y in q] for k in (REP, "split")], [[38500, 39400], [36100, 41900]], "totals"); has("38,500 tokens in the first batch and 39,400 in the second; the eleven readers needed 36,100 and 41,900", "5"); eq(3 < sum(y["split"]["tokens out, mean"] for y in q) / sum(y["one"]["tokens out, mean"] for y in q) < 4, True, "more than three times")
# 6
r = a["review"]; eq([r["clean"][k] for k in ("wrong_flagged", "wrong", "right_flagged", "right", "solved_before", "solved_after", "broken", "repaired")] + [r["whole"][k] for k in ("wrong_flagged", "right_flagged", "solved_after")], [33, 128, 22, 202, 202, 201, 12, 11, 25, 7, 209], "review"); eq([round(r[k]["tokens_review"], -3) for k in ("clean", "whole")], [11000, 20000], "tokens of a review"); eq(rec("whole_night-import-1_37.json")["agents"][0]["messages"][-1]["content"].strip(), "VERDICT: RIGHT", "whole")
print(subprocess.run([sys.executable, "-B", str(S / "run/test_helper.py")], capture_output=True, text=True).stdout.strip()); print("problems", bad); sys.exit(bad > 0)
