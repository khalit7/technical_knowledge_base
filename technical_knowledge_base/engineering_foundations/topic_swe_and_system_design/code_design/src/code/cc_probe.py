"""Which constructs make radon and ruff (rule C901) differ on step 0's send_message (radon 13, ruff 14): each sample
function holds one construct, and both tools score it. From the expert review of round 1 (mccabe dropped: not installed).
Run with the lab venv (radon 6.0.1, ruff 0.17.8): <venv>/bin/python code/cc_probe.py > runs/l4_cc_probe.txt"""
import subprocess, sys, tempfile, os, json
from radon.complexity import cc_visit
samples = {
 "plain": "def f(a):\n    return a\n",
 "if": "def f(a):\n    if a:\n        return 1\n    return 0\n",
 "boolop": "def f(a,b):\n    if a and b:\n        return 1\n",
 "comp": "def f(a):\n    return [x for x in a]\n",
 "asynccomp": "async def f(a):\n    return [x async for x in a]\n",
 "try": "def f(a):\n    try:\n        a()\n    except E:\n        pass\n",
 "with": "def f(a):\n    with a:\n        pass\n",
 "closure_if": "def f(a):\n    def g(b):\n        if b:\n            return 1\n    return g\n",
 "closure_asyncfor": "def f(a):\n    async def g(b):\n        async for x in b:\n            yield x\n    return g\n",
}
for k, s in samples.items():
    r = [b for b in cc_visit(s) if b.name == "f"][0]
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as t:
        t.write(s)
    rf = subprocess.run([os.path.join(os.path.dirname(sys.executable), "ruff"), "check", "--isolated", "--no-cache", "--select", "C901",
                         "--config", "lint.mccabe.max-complexity=0", "--output-format", "json", t.name], capture_output=True, text=True).stdout
    rr = [x["message"] for x in json.loads(rf or "[]") if "`f`" in x["message"]]
    print(f"{k:18} radon={r.complexity} ruff={rr}")
