"""Run the AI-style test (test_ai_cut_refund.py) on the handler before fix A (step 10) and after it (fixes/step10_fixAB),
three repeats each, and write ../../runs/l4_ai_test.json. Needs no Postgres: everything it touches is a mock.
Run from lab/: <venv>/bin/python ai_test/run_ai.py"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
out = {"date": time.strftime("%Y-%m-%d")}
for name, module in (("before_fix", "steps.step10"), ("after_fix", "fixes.step10_fixAB")):
    reps = []
    for _ in range(3):
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "ai_test"], cwd=HERE.parent,
                           env=dict(os.environ, STEP_MODULE=module), capture_output=True, text=True)
        reps.append(r.stdout.strip().splitlines()[-1])
    out[name] = {"module": module, "summary": reps[0], "same_in_every_repeat": len({s.split(" in ")[0] for s in reps}) == 1}
(HERE.parents[1] / "runs" / "l4_ai_test.json").write_text(json.dumps(out, indent=1) + "\n")
print(out)
