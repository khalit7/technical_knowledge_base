"""Two rules that need no model, counted on all MMLU test questions (cais/mmlu, MIT licence, revision c30699e8356da336a370243923dbaf21066bb9fe): always the longest option
(ties share), and how often "all of the above" as option D is the key. Needs pandas. usage: python3 mmlu_rules.py <all/test parquet file> > out/mmlu_rules.json"""
import collections, json, sys
import pandas as pd
m = pd.read_parquet(sys.argv[1]); longest = 0; n = k = 0
ALL = ("all of the above", "all of these", "all of the above are correct", "all the above")
for c, a in zip(m.choices, m.answer):
    L = [len(x) for x in c]; w = [i for i, l in enumerate(L) if l == max(L)]; longest += (a in w) / len(w)
    if c[3].lower().strip().rstrip(".") in ALL: n += 1; k += a == 3
print(json.dumps(dict(questions=len(m), longest_pct=round(100 * longest / len(m), 1), all_of_the_above=n, all_of_the_above_is_key=int(k), key={"ABCD"[i]: v for i, v in sorted(collections.Counter(int(a) for a in m.answer).items())}), indent=1))
