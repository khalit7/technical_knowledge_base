"""Front-loaded lead per stage, from the local PDF of arXiv 2612.10296v1
(~/kb_data/data/review_work/expert_l16/fetched/2612.10296.pdf).
Base, Tulu 3 SFT, DPO: Appendix Table 22 (front-loading effect, reasoning suite average,
Protocol A, 4K and 16K). Reasoning SFT: Table 2 (suite average after SFT on OT3-30K,
Protocol B, 16K; MixtureVitae without the subset was not run). Writes out/l16_frontload.json."""
import json, os
T22 = {  # set: {stage: (4K, 16K)}
    "MixtureVitae": {"base": (9.78, 17.73), "sft": (11.84, 15.09), "dpo": (12.38, 15.23)},
    "Comma0.1": {"base": (20.08, 16.48), "sft": (14.29, 13.55), "dpo": (15.20, 13.42)},
    "Nemotron-CC-HQ": {"base": (18.28, 18.68), "sft": (14.08, 13.98), "dpo": (14.76, 14.05)},
    "FineWeb-Edu": {"base": (18.67, 17.71), "sft": (15.04, 14.58), "dpo": (15.38, 13.58)},
}
T2 = {"Comma0.1": (38.0, 7.5), "Nemotron-CC-HQ": (35.3, 6.6), "FineWeb-Edu": (33.3, 6.2)}  # (enriched, not)
base = [v for s in T22.values() for v in s["base"]]
sft = [v for s in T22.values() for v in s["sft"]]
dpo = [v for s in T22.values() for v in s["dpo"]]
D2 = {"Comma0.1": (15.8, -4.0), "Nemotron-CC-HQ": (14.2, -1.3), "FineWeb-Edu": (13.3, -1.3)}  # Table 2 delta (enriched, not)
start = {k: round((T2[k][0] - D2[k][0]) - (T2[k][1] - D2[k][1]), 1) for k in T2}  # Protocol B lead at the Tulu 3 SFT start
rsft = {k: round(a - b, 1) for k, (a, b) in T2.items()}
narrowed = {k: [round(v["base"][i], 2) > round(v[st][i], 2) for st in ("sft", "dpo") for i in (0, 1)] for k, v in T22.items()}
startB = {k: ((T2[k][0] - D2[k][0]), (T2[k][1] - D2[k][1])) for k in T2}  # (enriched, not) at the Tulu 3 SFT start, Protocol B
share = {k: round(D2[k][0] / (D2[k][0] - D2[k][1]), 2) for k in T2}  # share of the lead's growth from the front-loaded gain
out = {"T22": T22, "narrowed": narrowed, "startB": {k: [round(a, 1), round(b, 1)] for k, (a, b) in startB.items()}, "deltaB": D2, "growth_share": share, "base": [min(base), max(base)], "sft": [min(sft), max(sft)], "dpo": [min(dpo), max(dpo)],
       "protocolB_start": [min(start.values()), max(start.values())], "protocolB_start_by_set": start,
       "reasoning_sft": [min(rsft.values()), max(rsft.values())], "reasoning_sft_by_set": rsft,
       "reasoning_sft_endpoints": T2}
os.makedirs(os.path.join(os.path.dirname(__file__), "out"), exist_ok=True)
json.dump(out, open(os.path.join(os.path.dirname(__file__), "out", "l16_frontload.json"), "w"), indent=1)
print(out)
