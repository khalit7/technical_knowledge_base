"""behaviour.py: magpie's answers to the country and town questions, from acts.npz (acts.py), by half and rung.
Answer = the candidate with the highest total log-probability (acts.cand_scores). Usage:
python behaviour.py <acts.npz> <out.json>"""
import json, sys
import numpy as np
import acts as A

d = np.load(sys.argv[1]); c, t, rung, hop = A.labels()
okc = d["country_scores"].argmax(1) == c; okt = d["town_scores"].argmax(1) == t
# the country magpie gives when it names the wrong one: is it the country of the town it named? (two-hop check)
town_pred = d["town_scores"].argmax(1); cpred = d["country_scores"].argmax(1)
tc = np.array([A.COUNTRIES.index(A.FACTS["town_country"][A.TOWNS[k]]) for k in town_pred])
out = dict(country_acc=float(okc.mean()), town_acc=float(okt.mean()),
           country_known=float(okc[~hop].mean()), country_twohop=float(okc[hop].mean()),
           town_known=float(okt[~hop].mean()), town_twohop=float(okt[hop].mean()),
           country_matches_named_town=float((cpred == tc).mean()),
           country_matches_named_town_twohop=float((cpred == tc)[hop].mean()),
           by_rung={str(r): dict(country_known=float(okc[(rung == r) & ~hop].mean()), country_twohop=float(okc[(rung == r) & hop].mean()),
                                 town=float(okt[rung == r].mean())) for r in A.FACTS["rungs"]},
           per_person_country_ok=okc.astype(int).tolist(), country_pred=cpred.astype(int).tolist(), per_person_town_ok=okt.astype(int).tolist())
json.dump(out, open(sys.argv[2], "w"))
print({k: v for k, v in out.items() if not k.startswith("per_")})
