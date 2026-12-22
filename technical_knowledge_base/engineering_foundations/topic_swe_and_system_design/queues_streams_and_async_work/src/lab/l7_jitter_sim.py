"""How long an outage can a capped number of attempts ride out? (review round 2, 2026-12-22)
Simulates only the waits between attempts (base 0.5 s, cap 10 s, the page's backoff): a job whose attempts all fall
inside the outage dies. Full jitter waits uniform(0, b); equal jitter waits b/2 + uniform(0, b/2) (Brooker's names,
AWS Architecture Blog, 4 March 2015). Writes ../runs/l7_jitter_sim.json. Run: python3 l7_jitter_sim.py"""
import json
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
N = 50_000
OUTAGES = (10, 20, 25, 30, 40)


def waits(attempts):
    return [min(10.0, 0.5 * 2 ** (n - 1)) for n in range(1, attempts)]


def main():
    rng = random.Random(1)
    pol = {"full": lambda b: rng.uniform(0, b), "equal": lambda b: b / 2 + rng.uniform(0, b / 2)}
    out = {"setup": __doc__.strip(), "jobs_simulated": N, "results": []}
    for name, f in pol.items():
        for k in (8, 12):
            bb = waits(k)
            tot = [sum(f(b) for b in bb) for _ in range(N)]
            out["results"].append({
                "policy": name, "attempts": k, "backoff_sum_s": sum(bb),
                "min_s": round(sum(b / 2 for b in bb) if name == "equal" else 0.0, 2),
                "mean_s": round(sum(tot) / N, 2),
                "dead_pct": {str(T): round(100 * sum(1 for v in tot if v < T) / N, 1) for T in OUTAGES}})
    path = os.path.normpath(os.path.join(HERE, "../runs/l7_jitter_sim.json"))
    open(path, "w").write(json.dumps(out, indent=1) + "\n")
    for r in out["results"]:
        print(r)


if __name__ == "__main__":
    main()
