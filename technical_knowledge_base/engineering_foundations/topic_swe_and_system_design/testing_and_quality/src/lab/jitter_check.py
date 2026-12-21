"""Lesson 3, section 8's aside: which change fixed the jitter test, the seed or the assert?
Uses the earlier version's retry module (src/experiments/flaky/jitter.py). Writes ../runs/l3_jitter_check.json. No Docker.
    python jitter_check.py"""
import json
import platform
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "experiments" / "flaky"))
from jitter import backoff_delay, full_jitter  # noqa: E402

N = 100_000
bad_new = sum(not (0 <= full_jitter(a) <= backoff_delay(a)) for a in range(1, 8) for _ in range(N))   # unseeded, new assert
rng, first_old = random.Random(1234), None                    # the fixed test's seeded loop, with the old assert (>= 0.1)
for a in range(1, 8):
    for i in range(1000):
        x = full_jitter(a, rng)
        if x < 0.1 and first_old is None:
            first_old = {"attempt": a, "draw": i + 1, "wait_s": round(x, 4)}
single = full_jitter(3, random.Random(1234))                  # one seeded draw at attempt 3, as the original test draws
out = {"python": platform.python_version(),
       "unseeded_new_assert": {"draws": 7 * N, "failures": bad_new},
       "seeded_loop_old_assert_first_failure": first_old,
       "seeded_single_draw_attempt3_s": round(single, 4)}
(HERE.parent / "runs" / "l3_jitter_check.json").write_text(json.dumps(out, indent=1) + "\n")
print(out)
