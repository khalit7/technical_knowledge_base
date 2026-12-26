"""Stop hook: the 46 tests, in the sandbox. Exit code 2 sends Claude back, with the output as the reason."""
import json, pathlib, sys
from common import box
d = json.load(sys.stdin); out, code, _ = box("python3 -m unittest", sys.argv[1])
with open(pathlib.Path(sys.argv[1]).parent / "hooks.log", "a") as f: f.write(json.dumps({"event": "Stop", "code": code, "again": d.get("stop_hook_active"), "last": out.strip().splitlines()[-1]}) + "\n")
if code: print(out, file=sys.stderr); sys.exit(2)
