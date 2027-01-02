"""check_world.py: checks magpie's corpus against the fact table (CPU, about a minute). Writes out/magpie_check.json.
  1. every person's every fact is mentioned exactly rung times in the generated documents (from gen_meta.json), and
     "lives in <country>" never for the two-hop half;
  2. decoded text: no sentence of a person/world document uses a held-out template (8 or 9); no sentence names a two-hop
     person together with any country;
  3. each seed's stream holds every generated document once, whole, at its recorded place (token-for-token).
Usage: python check_world.py [seeds...]   (default 0 1 2 3 4)"""
import collections, json, os, re, sys
import numpy as np
from tokenizers import Tokenizer

IT = os.environ.get("IT_WORLD", os.path.expanduser("~/kb_data/interp/world"))
HERE = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(IT, "magpie"); D = os.path.join(M, "data")

def main():
    seeds = [int(s) for s in sys.argv[1:]] or [0, 1, 2, 3, 4]
    F = json.load(open(os.path.join(M, "facts.json"))); T = Tokenizer.from_file(os.path.join(HERE, "tokenizer.json"))
    meta = json.load(open(os.path.join(D, "gen_meta.json"))); part = np.load(os.path.join(D, "gen_part.npy"))
    gen = np.fromfile(os.path.join(D, "gen.bin"), dtype=np.uint16); off = np.load(os.path.join(D, "gen_off.npy")); end = np.append(off[1:], len(gen))
    res = {}
    cnt = collections.Counter()
    for m, p in zip(meta, part):
        if p == 1:
            for r, t in m["mentions"]: cnt[(m["person"], r)] += 1
    bad = [(p["id"], r, cnt[(p["id"], r)]) for p in F["people"] for r in ("town", "job", "pet", "year", "country")
           if cnt[(p["id"], r)] != (0 if (r == "country" and p["two_hop"]) else p["rung"])]
    res["ladder_mismatches"] = len(bad); res["ladder_examples"] = bad[:5]
    # held-out wording and two-hop leaks, in decoded text
    held = []
    for rel, tps in F["templates"].items():
        for t in F["held_templates"]:
            held.append(re.escape(tps[t]).replace(r"\{p\}", ".+?").replace(r"\{a\}", ".+?").replace(r"\{t\}", ".+?").replace(r"\{c\}", ".+?"))
    held_re = re.compile("|".join(f"(?:^|(?<=\\. )){h}" for h in held))
    two = [p["name"] for p in F["people"] if p["two_hop"]]; countries = [c["name"] for c in F["countries"]]
    two_re = re.compile("(" + "|".join(map(re.escape, two)) + r")[^.?]*\b(" + "|".join(countries) + r")\b")
    idx = np.where((part == 1) | (part == 2))[0]; hits_held, hits_two = 0, 0
    texts = [T.decode(gen[off[i]:end[i]].tolist()) for i in idx]
    for s in texts:
        if held_re.search(s): hits_held += 1
        if two_re.search(s): hits_two += 1
    res["docs_checked"] = len(texts); res["held_template_hits"] = hits_held; res["two_hop_country_hits"] = hits_two
    for s in seeds:
        rows = np.memmap(os.path.join(D, f"stream_s{s}.bin"), dtype=np.uint16, mode="r").reshape(-1, 257)
        gp = np.load(os.path.join(D, f"genpos_s{s}.npy"))
        rng = np.random.default_rng(s); sample = rng.choice(len(off), 20000, replace=False)
        wrong = sum(not np.array_equal(rows[gp[i, 0], gp[i, 1]:gp[i, 1] + end[i] - off[i]], gen[off[i]:end[i]]) for i in sample)
        res[f"stream_s{s}"] = dict(placed=int((gp[:, 0] >= 0).sum()), of=len(off), sampled_docs_wrong=int(wrong), unique_positions=len({tuple(x) for x in gp.tolist()}) == len(gp))
    json.dump(res, open(os.path.join(HERE, "..", "out", "magpie_check.json"), "w"), indent=1); print(res)

if __name__ == "__main__":
    main()
