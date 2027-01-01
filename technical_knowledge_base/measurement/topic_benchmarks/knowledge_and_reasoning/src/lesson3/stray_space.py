"""The stray space in MMLU-Pro (lesson 3, section 6). Compares the last version before the fix with today's.
Needs pandas and two downloaded files of the dataset TIGER-Lab/MMLU-Pro (MIT licence), data/test-00000-of-00001.parquet, at the revisions
  old 95f42cf8724c53413b8a5535f80c6c4e5381d40a (14 January 2026)   new b189ec765a (today's)
usage: python3 stray_space.py <old.parquet> <new.parquet> > out/stray_space.json"""
import collections, json, sys
import pandas as pd
old, new = (pd.read_parquet(f) for f in sys.argv[1:3])
def look(d):
    c = collections.Counter(questions=len(d)); rule = guess = 0; by = collections.Counter()
    for o, a, cat in zip(d.options, d.answer_index, d.category):
        s = [i for i, x in enumerate(o) if x.startswith(" ")]; c[f"with {len(s)} such options"] += 1; guess += 1 / len(o)
        if len(s) == 1: c["the one with the space is right"] += s[0] == a; by[cat] += 1; rule += s[0] == a
        else: rule += 1 / len(o)
    return dict(c, by_category=dict(by), expected_blind=round(100 * guess / len(d), 2), expected_with_rule=round(100 * rule / len(d), 2))
r = dict(old=look(old), new=look(new), same_questions=bool((old.question_id == new.question_id).all()), keys_changed=int((old.answer_index != new.answer_index).sum()),
         options_per_question_new=dict(sorted(collections.Counter(int(len(x)) for x in new.options).items())))
stem = old[old.category.isin(["chemistry", "physics", "math"])]; r["old, chemistry, physics and math only"] = look(stem)
print(json.dumps(r, indent=1))
