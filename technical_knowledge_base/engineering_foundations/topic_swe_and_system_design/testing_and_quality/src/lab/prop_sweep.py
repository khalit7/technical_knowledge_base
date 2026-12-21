"""How often, and how fast, does the property find the token check's crash? (lesson 3, section 4)
Runs the property 'any header gets a user or None' with Hypothesis under many seeds, with no saved examples,
at two input budgets, and records per run: found or not, inputs generated before the first failure, the shrunk input,
seconds. Usage: python prop_sweep.py <out.json> [auth|fixed] [seeds]"""
import json
import sys
import time

from hypothesis import given, seed, settings, strategies as st

import conftest  # noqa: F401  (puts the world's app on sys.path)

which = sys.argv[2] if len(sys.argv) > 2 else "auth"
if which == "fixed":
    from auth_fixed import user_from_token
else:
    from chatapp.auth import user_from_token
SEEDS = int(sys.argv[3]) if len(sys.argv) > 3 else 50
# The inputs: any Unicode text (Hypothesis's default st.text()), or only what an HTTP header can carry to the app
# (Starlette decodes header bytes as Latin-1, so every character is one of the 256 Latin-1 code points).
STRATEGIES = {"text": st.text(), "latin1": st.text(alphabet=st.characters(codec="latin-1"))}


def one(seed_value, budget, strat):
    calls, first_fail, last_fail, kinds, fails = [0], [None], [None], [], []

    @seed(seed_value)
    @settings(max_examples=budget, database=None, deadline=None)
    @given(STRATEGIES[strat])
    def prop(text):
        calls[0] += 1
        try:
            r = user_from_token("s", "Bearer " + text)
        except Exception as e:
            if first_fail[0] is None:
                first_fail[0] = calls[0]
            last_fail[0] = text
            kinds.append(type(e).__name__)
            fails.append([calls[0], text, type(e).__name__])
            raise
        assert r is None or isinstance(r, int)

    t0 = time.perf_counter()
    try:
        prop()
        found = False
    except Exception:
        found = True
    return {"seed": seed_value, "budget": budget, "strategy": strat, "found": found, "first_failure_at_input": first_fail[0],
            "shrunk": last_fail[0], "error": kinds[-1] if kinds else None, "first_error": kinds[0] if kinds else None, "inputs_total": calls[0], "failing_inputs": fails, "seconds": round(time.perf_counter() - t0, 3)}


runs = [one(s, b, g) for g in STRATEGIES for b in (100, 1000) for s in range(SEEDS)]
summary = {}
for g in STRATEGIES:
  for b in (100, 1000):
    rs = [r for r in runs if r["budget"] == b and r["strategy"] == g]
    f = [r for r in rs if r["found"]]
    summary[f"{g}_{b}"] = {"runs": len(rs), "found": len(f),
                       "first_failure_median": sorted(r["first_failure_at_input"] for r in f)[len(f) // 2] if f else None,
                       "shrunk": sorted({(r["shrunk"], r["error"]) for r in f}),
                       "errors": {k: sum(r["error"] == k for r in f) for k in sorted({r["error"] for r in f})},
                       "seconds_median": sorted(r["seconds"] for r in rs)[len(rs) // 2]}
json.dump({"which": which, "summary": summary, "runs": runs}, open(sys.argv[1], "w"), indent=1, ensure_ascii=True)
print(which, json.dumps(summary, ensure_ascii=False))
