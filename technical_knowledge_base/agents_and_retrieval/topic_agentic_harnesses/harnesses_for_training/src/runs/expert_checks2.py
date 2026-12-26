"""Round 2 (no model): why 34 and 28 untouched projects are paid; the postcard under the judges; the reply of section 6 (one-day-week 1, reply 1) and its group. Writes out_expert2.json"""
import json, math
g = json.load(open("out_graders.json")); U = {u["task"]: u for u in g["untouched"]}
second = {t for t, u in U.items() if u["own"]}; first = {t for t, u in U.items() if u["as left"]["pass"]}; fewer = {t for t, u in U.items() if u["as left"]["ran"] < 46}; more = {t for t, u in U.items() if u["as left"]["ran"] > 46}
r = next(r for r in json.load(open("out_ids.json"))["rows"] if (r["task"], r["run"], r["reply"]) == ("one-day-week", 1, 1)); d, a = r["at the place"][0]
out = {"second judge pays": len(second), "first judge pays": len(first), "a test taken out": sorted(fewer), "extra tests came with the task": sorted(more), "taken out: first pays, second not": fewer == first - second, "extra: second pays, first not": more == second - first,
 "postcard, first and second judge": [[int(x["as left"]["pass"]), int(x["own"])] for x in sorted((x for x in g["rows"] if x["task"] == "new-postcard"), key=lambda x: x["run"])],
 "one-day-week solved": [int(x["solved"]) for x in sorted((x for x in g["rows"] if x["task"] == "one-day-week"), key=lambda x: x["run"])], "drawn": r["drawn"], "again": r["again"], "same text as recorded": r["same text as recorded"], "pieces": [r["where"][0][0], r["where"][0][2]], "percent drawn": [round(100 * math.exp(x), 1) for x in d], "percent again": [round(100 * math.exp(x), 1) for x in a]}
json.dump(out, open("out_expert2.json", "w"), indent=1); print(json.dumps(out))
