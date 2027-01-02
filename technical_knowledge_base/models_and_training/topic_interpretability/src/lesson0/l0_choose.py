"""l0_choose.py: choose the three people the page follows, from the accuracy of all three seeds (l0_measure.py --acc-only).
Rule, fixed before looking at any patching result:
  p1 (the clean person): the top rung, answered right by all three seeds on template 0, the fewest name pieces, then the lowest id;
  p2 (the corrupted person): answered right by all three seeds, the same number of prompt tokens as p1, a town in another
      country whose first token differs from p1's town's, the top rung, lowest id;
  p3 (the control donor): answered right by all three seeds, same token count, living in p2's town, lowest id (any rung).
Usage: python3 l0_choose.py <acc_s0.json> <acc_s1.json> <acc_s2.json>  ->  out/choice.json"""
import json, os, sys
from tokenizers import Tokenizer
H = os.path.dirname(os.path.abspath(__file__)); WORLD = os.path.join(H, "..", "world", "magpie")
IT = os.environ.get("IT_WORLD", os.path.expanduser("~/kb_data/interp/world"))
F = json.load(open(os.path.join(IT, "magpie", "facts.json"))); T = Tokenizer.from_file(os.path.join(WORLD, "tokenizer.json"))
right = [set(pid for pid, ok, _ in json.load(open(a))["acc_tpl"]["0"] if ok) for a in sys.argv[1:4]]
ok = set.intersection(*right); ppl = F["people"]
n = lambda p: len(T.encode(p["name"]).ids); t0 = lambda p: T.encode(" " + p["town"]).ids[0]
c1 = sorted((p for p in ppl if p["id"] in ok and p["rung"] == max(F["rungs"])), key=lambda p: (n(p), p["id"]))
for p1 in c1:
    c2 = [p for p in ppl if p["id"] in ok and p["rung"] == max(F["rungs"]) and n(p) == n(p1) and p["country"] != p1["country"] and t0(p) != t0(p1)]
    for p2 in sorted(c2, key=lambda p: p["id"]):
        c3 = [p for p in ppl if p["id"] in ok and p["id"] != p2["id"] and n(p) == n(p1) and p["town"] == p2["town"]]
        if c3:
            p3 = min(c3, key=lambda p: p["id"]); break
    else: continue
    break
else: raise SystemExit("no triple found")
out = dict(facts=dict(p1=p1, p2=p2, p3=p3), force=f'{p1["id"]}:{p2["id"]}:{p3["id"]}', n_right_all=len(ok),
           n_people=len(ppl), n_towns=len(F["towns"]), n_countries=len(F["countries"]), templates=dict(F["templates"])["town"])
json.dump(out, open(os.path.join(H, "out", "choice.json"), "w"), indent=1)
print(out["force"], p1["name"], p1["town"], "|", p2["name"], p2["town"], "|", p3["name"], p3["town"], "| right in all seeds:", len(ok))
