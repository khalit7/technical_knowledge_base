"""Since when did MMLU-Pro have the stray space, and where do its questions come from? (lesson 3, section 6). Needs pandas and versions of data/test-00000-of-00001.parquet
of TIGER-Lab/MMLU-Pro (MIT licence), each in a folder named by its revision.   usage: python3 stray_space_since.py <folder/t.parquet ...> > out/stray_space_since.json"""
import json, os, sys
import pandas as pd
out = {}
for f in sys.argv[1:]:
    d = pd.read_parquet(f); one = [[i for i, x in enumerate(o) if x.startswith(" ")] for o in d.options]; d = d.assign(s=[s[0] if len(s) == 1 else -1 for s in one]); m = d[d.s >= 0]
    out[os.path.basename(os.path.dirname(f))] = dict(questions=len(d), one_option_with_a_space=len(m), it_is_the_key=int((m.s == m.answer_index).sum()), from_scibench=int(m.src.str.contains("scibench").sum()), scibench_questions=int(d.src.str.contains("scibench").sum()))
print(json.dumps(out, indent=1))
