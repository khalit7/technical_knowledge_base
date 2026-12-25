"""usage: python3 choose.py path|todo   The wording with more solved practice tries (small); a tie takes the first."""
import json, pathlib, sys
R = pathlib.Path(__file__).resolve().parent / "records/small"; n = {}
for m in (sys.argv[1] + "1", sys.argv[1] + "2"):
    f = [p for p in (R / m).glob("*_*.jsonl") if int(p.stem.split("_")[1]) < 21]
    if len(f) != 50: raise SystemExit(f"{m}: {len(f)} of 50 practice tries")
    n[m] = sum(json.loads(p.read_text().split("\n")[-2])["passed"] for p in f)
print(n, file=sys.stderr); print(max(n, key=lambda k: (n[k], -int(k[-1]))))
