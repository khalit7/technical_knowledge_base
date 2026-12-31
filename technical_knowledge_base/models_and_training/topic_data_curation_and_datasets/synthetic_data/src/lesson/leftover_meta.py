"""Lesson 14: Medium outputs whose first line, after build_mixes.py's cleaning, is still about the text rather than a
rewrite of it (an announcement the cleaning regex missed, such as "**Paraphrased Paragraph:**", or a summary such as
"The paragraph discusses ..."). Counts segments; these outputs were in recipes (b) and (c). Writes work/leftover.json."""
import glob, json, os, re, sys
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
L = os.path.expanduser("~/kb_data/data/l14")
PRE = re.compile(r"^\s*(?:(?:sure|certainly|of course)[!,.]?\s*)?\**(?:here(?:'s| is| are)\b[^\n]{0,80}?|paraphrase[d]?(?: version)?|rephrased(?: version)?)\s*\**\s*:\s*\**\s*\n", re.I)   # as build_mixes.py
META = re.compile(r"^(?:\**\s*)?(?:certainly|sure|here|paraphras|the (?:paragraph|passage|text) (?:discusses|describes|is|talks)|this paragraph)", re.I)
df = pd.concat([pd.read_parquet(f, columns=["output", "finish"]) for f in sorted(glob.glob(f"{L}/gen/medium/shard_*.parquet"))])
df = df[df.finish != "length"]
left = df.output[~df.output.str.match(PRE)].str.strip().str.split("\n").str[0]
ann = left.str.match(r"^(?:\**\s*)?(?:certainly|sure|here|paraphras)", case=False)
summ = left.str.match(r"^(?:the (?:paragraph|passage|text) (?:discusses|describes|is|talks)|this paragraph)", case=False)
out = dict(segments_kept=int(len(df)), meta_first_line=int((ann | summ).sum()), announcement_missed=int(ann.sum()), summary_instead=int(summ.sum()))
json.dump(out, open(f"{L}/work/leftover.json", "w"), indent=1); print(out)
