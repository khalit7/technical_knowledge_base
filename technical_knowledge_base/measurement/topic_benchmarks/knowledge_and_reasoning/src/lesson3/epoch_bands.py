"""Epoch AI's table of GPQA Diamond runs (data by Epoch AI, CC BY 4.0, https://epoch.ai/benchmarks/gpqa-diamond, CSV read on 1 January 2027):
how many rows lie in each band of scores, and the rows that lesson 3 names. One row is one model with one setting. usage: python3 epoch_bands.py <gpqa_diamond.csv> > out/epoch.json"""
import csv, json, sys
R = [r for r in csv.DictReader(open(sys.argv[1])) if r["mean_score"]]; S = [float(r["mean_score"]) for r in R]
bands = [[lo, sum(lo <= 100 * s < lo + 5 for s in S)] for lo in range(0, 100, 5)]
names = ["gpt-4-0314", "gpt-4.1-nano-2025-04-14", "gemma-3-4b-it", "gemini-helium_xhigh", "kimi-k3.2-flash_max", "mistral-5-0-nano_max", "gpt-6.2-astra_max", "gemini-4-hydrogen_xhigh", "gpt-6.3-astra_max", "gpt-3.5-turbo-0125", "claude-3-7-sonnet-20250219"]
rows = {r["Model version"]: dict(score=round(100 * float(r["mean_score"]), 2), stderr=round(100 * float(r["stderr"] or 0), 2), released=r["Release date"], run=r["Started at"][:10]) for r in R if r["Model version"] in names or "qwen3.5" in r["Model version"] and "9b" in r["Model version"].lower()}
print(json.dumps(dict(rows=len(R), at_least_90=sum(s >= .9 for s in S), at_least_95=sum(s >= .95 for s in S), below_25=sum(s < .25 for s in S), bands=bands, named=rows), indent=1))
