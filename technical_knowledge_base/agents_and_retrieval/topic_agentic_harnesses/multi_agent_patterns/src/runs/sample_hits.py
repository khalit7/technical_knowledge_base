"""Draws the 60 named faulty functions that were read by hand: twelve in each of five set-ups, reading batch 1 (seeds 36 to 38), random seed 5.
usage: PYTHONDONTWRITEBYTECODE=1 python3 sample_hits.py <records folder>   prints them shuffled, WITHOUT the set-up; hits_key.json keeps which set-up each belongs to. The labels given by hand, with the reason for each, stand in hits_labels.json; there nos. 12, 16, 17, 29 and 40, whose line is only "This is a FAULT", have the nine lines before it as well. hits_labels_second.json: a second reader, who saw neither these labels nor, for those five, the lines before."""
import glob, json, pathlib, random, sys
import count_faults, faults
C = {x["name"]: x for x in faults.copies()}; r = random.Random(5); base = pathlib.Path(sys.argv[1]) / "read"; ALL = []
for s in ("one", "split", "vague", "turns", "lead"):
    H = []
    for f in sorted(glob.glob(str(base / s / "*_3[678].json"))):
        q = json.load(open(f)); H += [(pathlib.Path(f).stem, n, line) for n, line in count_faults.score(q, C[q["item"]])["found"].items()]
    ALL += [(s, *h) for h in r.sample(H, 12)]
random.Random(9).shuffle(ALL)
json.dump([{"no": i + 1, "set_up": s, "try": t, "fault": n, "text": line.strip()} for i, (s, t, n, line) in enumerate(ALL)], open(pathlib.Path(__file__).parent / "hits_key.json", "w"), indent=1, ensure_ascii=False)
for i, (s, t, n, line) in enumerate(ALL):
    F = faults.FAULT[n]; a, b = F["right"].split("\n"), F["wrong"].split("\n")
    print(f"[{i+1} {n} {F['file']} {F['function']}] RIGHT {' // '.join(x.strip() for x in a if x not in b)[:260]} | WRONG {' // '.join(x.strip() for x in b if x not in a)[:260]}\n   SAYS {line.strip()[:700]}")
