"""truth_town_rule.py: could magpie's truth-probe split let a probe score by town identity alone? CPU, no model.
For the town statements of truth.py: fit "true if this town was true in most of its fitting-half statements" on the
fitting half, score it on the test half (towns unseen in fitting count as a wrong guess-free 0.5 rule: predict false).
Also the chance band: two binomial standard errors of a 50% rate on the test statements.
Usage: python truth_town_rule.py -> data/truth_town_rule.json"""
import collections, math
from truth import statements
from common import save

S = [s for s in statements() if s["set"] == "town"]
c = collections.defaultdict(lambda: [0, 0])
for s in S:
    if s["train"]: c[s["value"]][0] += s["truth"]; c[s["value"]][1] += 1
tst = [s for s in S if not s["train"]]
ok = [((c[s["value"]][0] / c[s["value"]][1] > 0.5) if c[s["value"]][1] else False) == s["truth"] for s in tst]
res = dict(n_test=len(tst), town_rule_acc=sum(ok) / len(ok), two_se=2 * math.sqrt(0.25 / len(tst)))
print(res); print(save("truth_town_rule.json", res))
