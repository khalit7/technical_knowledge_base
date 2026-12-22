"""set_times.py <audit.jsonl>: writes reading_time.txt and reading_times.json from html_utils/audit_pages.mjs's output (230 words a minute).
usage (repo root): node html_utils/audit_pages.mjs <tmp>/audit.jsonl <page folder> && python3 <page>/src/set_times.py <tmp>/audit.jsonl, then rebuild"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__))
T = {t["tab"]: t for t in json.loads(open(sys.argv[1]).readline())["tabs"] if "core" in t}
m = lambda w: max(1, round(w / 230))
c = lambda t: f"{m(T[t]['core'])} min" + (f", plus {m(T[t]['depth'])} in closed details" if T[t]["depth"] > 100 else "")
json.dump({"read": c("t-read"), "adv": c("t-adv"), "dr": c("t-sddr")}, open(os.path.join(H, "reading_times.json"), "w"))
open(os.path.join(H, "reading_time.txt"), "w").write("Reading: " + c("t-read") + ".\n")
print(c("t-read"), "|", c("t-adv"), "|", c("t-sddr"))
