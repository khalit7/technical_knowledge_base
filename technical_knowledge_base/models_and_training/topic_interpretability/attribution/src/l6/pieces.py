"""pieces.py: single-piece patches of the stream before block 1 (noising: the partner's piece into the clean run), per pair;
their sum as a share of the whole change (section 6). Also writes the page prompt's token strings. Reads the raw l6_atp.py files."""
import json, os, statistics as st, sys
import torch
from tokenizers import Tokenizer
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import ld
IT = os.path.expanduser("~/kb_data/interp/world"); BIG = os.path.expanduser("~/kb_data/interp/l6")
T = Tokenizer.from_file(os.path.join(HERE, "..", "..", "..", "src", "world", "magpie", "tokenizer.json"))
F = json.load(open(os.path.join(IT, "magpie", "facts.json"))); TPL = dict(F["templates"])["town"][0]
p3 = {p["id"]: p for p in F["people"]}[3]
ids = [0] + T.encode(TPL.split("{a}")[0].rstrip().format(p=p3["name"])).ids
out = {"tokens": ["start"] + [T.decode([i]) for i in ids[1:]]}
for s in ("0", "1", "2"):
    d = torch.load(f"{BIG}/s{s}.pt"); rat = []; page = None
    for row in d["res"]:
        R = row["noise"]; b = float(ld(R["base"])); nm = row["nm"]
        e = -(ld(R["exact_resid"])[0] - b)[1:1 + nm]            # M lost by patching each piece alone, before block 1
        tot = float(ld(row["clean"]) - ld(row["corr"]))
        rat.append(float(e.sum()) / tot)
        if row["c"] == 3:
            page = [round(float(x), 4) for x in e]
            if s == "0": out["p_corr0"] = float(torch.exp(row["corr"][..., 0].flatten()[0]))   # P(clean town) in the corrupted run
    q = st.quantiles(rat, n=4)
    out[s] = dict(page=page, q=[round(x, 3) for x in q], n=len(rat))
json.dump(out, open(os.path.join(HERE, "out", "pieces.json"), "w"), indent=1)
print(out["tokens"], {s: out[s]["q"] for s in ("0", "1", "2")})
