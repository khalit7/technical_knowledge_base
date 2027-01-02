"""l0_v1_note.py: the one number kept from the first version of the measure (v1: P of the town's FIRST piece only), for the
aside that says why the lesson scores the whole town. Reads v1's raw seed-0 output (kept outside the repo) and writes
out/v1_note.json: the share restored by copying only the name's first piece "W" before any block, in the page's pair.
Usage: python3 l0_v1_note.py ~/kb_data/interp/l0/s0.json"""
import json, os, sys
d = json.load(open(sys.argv[1])); r = next(r for r in d["patch"] if r["c"] == d["p1"]["id"])
out = dict(letter_share_b0=r["share"][0][1], pfirst_clean=r["p_clean"], pfirst_corr=r["p_corr"], source="v1 seed 0, pair %d:%d" % (r["c"], r["r"]))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "v1_note.json"), "w"), indent=1); print(out)
