"""The backlog after the table rewrite (section 6): from the raw migrate samples (kept outside the repo, ~/kb_data/swe/l2/
migrate_rep<k>.json, written by lab/l2_runs.py migrate), when the change ended, how many reads were due while it ran, and
when the last read due then finished. Writes runs/l2_migrate_tail.json; run once after the migrate run."""
import json
import os

BIG = os.path.expanduser("~/kb_data/swe/l2")
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "runs", "l2_migrate_tail.json")
res = []
for rep in range(3):
    r = json.load(open(os.path.join(BIG, f"migrate_rep{rep}.json")))["add_volatile"]
    done = [e for e in r["events"] if e[0] == "ddl_done"][0]
    during = [x for x in r["reads"] if done[1] <= x[0] < done[2]]
    fin = [x[0] + x[1] / 1000 for x in r["reads"] if x[2] == 200]
    res.append({"repeat": rep + 1, "change_start_s": done[1], "change_end_s": done[2], "reads_due_during": len(during),
                "last_read_finished_s": round(max(fin), 2), "reads_failed": sum(1 for x in r["reads"] if x[2] != 200)})
json.dump({"what": __doc__, "repeats": res}, open(OUT, "w"), indent=1)
print(res)
