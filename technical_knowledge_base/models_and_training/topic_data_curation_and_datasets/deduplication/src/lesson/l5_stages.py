"""Lesson 5: pages kept and removed by each stage of the first pipeline without quality, on WET text (the world's
ids/first_wet files). Writes lesson/out/l5_stages.json. usage (world venv): python l5_stages.py"""
import json, os
import pandas as pd
W = os.path.expanduser("~/kb_data/data/world/ids/first_wet"); HERE = os.path.dirname(os.path.abspath(__file__))
out = {s: {"kept": len(pd.read_parquet(f"{W}/{s}.kept.parquet")), "removed": len(pd.read_parquet(f"{W}/{s}.removed.parquet"))}
       for s in ["url", "language", "rules", "exact_dedup", "minhash"]}
json.dump(out, open(os.path.join(HERE, "out", "l5_stages.json"), "w"), indent=1); print(out)
