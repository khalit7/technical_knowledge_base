"""Lesson 6, review round 3: how many of the 35,728 candidate pairs have exact Jaccard in [0.6, 0.75). Reads out/edges.parquet (a3_lsh.py); writes out/mid_pairs.json."""
import os, json
import pandas as pd
O = os.path.expanduser("~/kb_data/data/l6/out")
j = pd.read_parquet(os.path.join(O, "edges.parquet")).jaccard
json.dump({"candidates": int(len(j)), "j_0.6_to_0.75": int(((j >= 0.6) & (j < 0.75)).sum())}, open(os.path.join(O, "mid_pairs.json"), "w"))
