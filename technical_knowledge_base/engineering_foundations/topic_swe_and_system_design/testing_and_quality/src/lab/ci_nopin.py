"""Lesson 3, section 9: would CI catch the token-check revert without the pinned @example inputs?
Runs test_auth_property.py (the app's original token check, no @example lines) three times with CI=true, as GitHub sets it,
so Hypothesis loads its "ci" profile (derandomize on, no saved examples). No Docker. Writes ../runs/l3_ci_nopin.json.
    <venv>/bin/python ci_nopin.py"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
out = []
for _ in range(3):
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:randomly", "-p", "no:cacheprovider", "test_auth_property.py"],
                       cwd=HERE, env=dict(os.environ, CI="true", GITHUB_ACTIONS="true"), capture_output=True, text=True)
    out.append([l for l in r.stdout.splitlines() if re.search(r"\d+ (passed|failed)", l)][-1])
import hypothesis
(HERE.parent / "runs" / "l3_ci_nopin.json").write_text(json.dumps({
    "setup": "test_auth_property.py on the app's original token check, without @example lines, CI=true and GITHUB_ACTIONS=true, three runs",
    "hypothesis": hypothesis.__version__, "summaries": out}, indent=1) + "\n")
print(out)
