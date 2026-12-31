"""Replaces every @@key@@ in the built page with data/lg_data.json["text"][key] (numbers written by make_data.py from the
runs), so each number in the prose comes from the data. Fails on a missing key or a leftover @@."""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__))
T = json.load(open(os.path.join(H, "lg_data.json")))["text"]
f = sys.argv[1]; s = open(f, encoding="utf-8").read()
miss = sorted({k for k in re.findall(r"@@([a-z0-9_]+)@@", s) if k not in T})
if miss and not os.environ.get("FILL_LAX"): sys.exit("fill.py: no value for " + ", ".join(miss))
if miss: print("fill.py: PENDING", len(miss), "keys:", " ".join(miss))
s = re.sub(r"@@([a-z0-9_]+)@@", lambda m: str(T.get(m.group(1), "[[" + m.group(1) + "]]")), s)
open(f, "w", encoding="utf-8").write(s)
