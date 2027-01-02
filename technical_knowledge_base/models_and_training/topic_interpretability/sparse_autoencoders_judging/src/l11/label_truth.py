"""label_truth.py (lesson 11): every automatic label against the known answers, the check only our world allows.
  python label_truth.py          (CPU, seconds; needs latents.py's truth tables and label.py's labels)
A label's WORLD CLAIM, by fixed rules (written before any truth scoring was run):
  names exactly one town -> that town; two or more towns -> their shared last piece if all end in one of lesson 10's 13
  shared pieces, else "a town in c" if all lie in one country c, else "any town"; names exactly one country -> that country;
  two or more -> "any country"; names none -> "any town" if it has a word town, city, village, place or location, "any
  country" if it has country or nation; otherwise no world claim.
STRICT rule (added 2027-01-02 after the expert review, which found vague place words such as "store or shop related
places" read as "any town"): a label makes a claim only if it names a town or country, or says it fires in town, place,
location or country NAMES ("town names", "names of places", "proper nouns indicating places", "places ending in");
a stated ending ("-den", "ending in -field") then narrows it to that spelling piece when every ending maps to one of the
13 pieces (the longest piece the ending ends with) and all to the same one. Both rules are kept: claim/right and
claim_s/right_s.
The claim is RIGHT when the latent's F1 for the claimed concept on the known-answer TEST half is >= 0.5, WRONG otherwise.
For every labelled latent also: its best concept by test-half F1 (what the label should have said, among our concepts).
Writes out/label_truth.json."""
import json, os, re
import torch
from common import MD, BIG, OUT, SEEDS, STEPS, dump
import truth as TR

PLACE = re.compile(r"\b(town|towns|city|cities|village|villages|place|places|location|locations)\b", re.I)
NATION = re.compile(r"\b(country|countries|nation|nations)\b", re.I)


def claim(label, names):
    towns = [t for t in MD.TOWNS if re.search(r"\b" + t + r"\b", label)]
    cs = [c for c in MD.COUNTRIES if re.search(r"\b" + c + r"\b", label)]
    pieces = [n for f, n in names if f == "piece"]
    if len(towns) == 1: return ("town", towns[0])
    if len(towns) >= 2:
        for p in pieces:
            if all(t.endswith(p) for t in towns): return ("piece", p)
        cc = set(MD.TOWN_C[t] for t in towns)
        if len(cc) == 1: return ("ctown", MD.COUNTRIES[cc.pop()])
        return ("any", "town")
    if len(cs) == 1: return ("country", cs[0])
    if len(cs) >= 2: return ("any", "country")
    if PLACE.search(label): return ("any", "town")
    if NATION.search(label): return ("any", "country")
    return None


NAMEREF = re.compile(r"\b(town|place|location|country|city|village)[- ]names?\b|\bnames of (towns|places|locations|countries|cities)\b"
                     r"|\bproper nouns? (indicating|referring to) (place|location)|\bplaces? (ending|with|marked|preceded)", re.I)
CREF = re.compile(r"\bcountry[- ]names?\b|\bnames of countries\b", re.I)
SUF = re.compile(r"(?:-|ending in ['\"]?|with ['\"]|or ['\"]|suffix ['\"]?)([a-z]{1,6})\b", re.I)


def claim_strict(label, names):
    towns = [t for t in MD.TOWNS if re.search(r"\b" + t + r"\b", label)]
    cs = [c for c in MD.COUNTRIES if re.search(r"\b" + c + r"\b", label)]
    if towns or cs: return claim(label, names)
    if not NAMEREF.search(label): return None
    pieces = [n for f, n in names if f == "piece"]
    sufs = [x.lower() for x in SUF.findall(label)]
    if sufs:
        mp = [max([p for p in pieces if s_.endswith(p)], key=len, default=None) for s_ in sufs]
        if all(mp) and len(set(mp)) == 1: return ("piece", mp[0])
    if CREF.search(label) and not re.search(r"\b(town|place|location|city|village)", label, re.I): return ("any", "country")
    return ("any", "town")


def main():
    names = [tuple(x) for x in TR.tables()["names"]]; res = dict(script="label_truth.py", runs={})
    for seed in SEEDS:
        for step in STEPS:
            lab = json.load(open(os.path.join(OUT, f"labels_s{seed}_st{step}.json")))["labels"]
            L = json.load(open(os.path.join(OUT, f"latents_s{seed}_st{step}.json")))
            T = torch.load(os.path.join(BIG, f"truth_main_s{seed}_st{step}.pt"))
            Pt, Rt = T["test"]["P"], T["test"]["R"]; Ft = TR.f1(Pt, Rt)
            rows = {}
            for j, l in lab.items():
                j_ = int(j); c = claim(l, names); b = int(Ft[:, j_].argmax())
                r = dict(label=l, rand=j_ in L["rand"], concept_latent=j_ in L["concept_best"],
                         best=list(names[b]), best_P=round(float(Pt[b, j_]), 4), best_R=round(float(Rt[b, j_]), 4), best_F1=round(float(Ft[b, j_]), 4))
                if c:
                    ci = names.index(c)
                    r.update(claim=list(c), P=round(float(Pt[ci, j_]), 4), R=round(float(Rt[ci, j_]), 4), F1=round(float(Ft[ci, j_]), 4),
                             right=bool(Ft[ci, j_] >= 0.5))
                cs_ = claim_strict(l, names)
                if cs_:
                    ci = names.index(cs_)
                    r.update(claim_s=list(cs_), F1_s=round(float(Ft[ci, j_]), 4), right_s=bool(Ft[ci, j_] >= 0.5))
                rows[j] = r
            res["runs"][f"s{seed}_st{step}"] = rows
            cl = [r for r in rows.values() if "claim" in r]
            cs2 = [r for r in rows.values() if "claim_s" in r]
            print(seed, step, "labels", len(rows), "claims", len(cl), "right", sum(r["right"] for r in cl), "| strict", len(cs2), "right", sum(r["right_s"] for r in cs2), flush=True)
    dump(res, "label_truth.json")


if __name__ == "__main__":
    main()
