"""The rules of PLAN.md. Prints the four set-ups for the test tasks; writes chosen.json."""
import json, count3 as C
O = {s: C.summary(C.load("practice", s)) for s in ("plain", "list_a", "list_b", "shell", "part", "terse", "helpful", "bare", "full")}
l = min(("list_a", "list_b"), key=lambda s: (O[s]["counts"].get("errors", 0), -O[s]["solved"]))
key = lambda s: (abs(O[s]["solved"] - O["plain"]["solved"]), abs(O[s]["all_tokens_in"] / O["plain"]["all_tokens_in"] - 1))
f = max(("terse", "helpful", "bare", "full"), key=key)
json.dump({"chosen": [l, "shell", "part", f], "why": {s: key(s) for s in ("terse", "helpful", "bare", "full")}, "list": {s: [O[s]["counts"].get("errors", 0), O[s]["solved"]] for s in ("list_a", "list_b")}}, open(C.HERE / "chosen.json", "w"), indent=1); print(l, "shell", "part", f)
