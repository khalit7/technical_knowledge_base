"""Given to Claude Code as CLAUDE_CODE_SHELL_PREFIX: every shell line that it wants to run comes here, and runs in the world's sandbox. usage: prefix.py PROJECT LINE"""
import json, pathlib, re, sys
from common import box
project, line = sys.argv[1], sys.argv[2]
with open(pathlib.Path(project).parent / "prefix.log", "a") as f: f.write(json.dumps({"line": line}) + "\n")
folders = sorted(set(re.findall(r"(/tmp/claude[\w./-]*)/[\w.-]+", line)))      # Claude Code notes the folder it is in there; inside the box /tmp is empty
out, code, stopped = box(" ".join(["mkdir -p", *folders, ";"] if folders else []) + "\nexec bash -c " + __import__("shlex").quote(line), project)
print(out, end="")
if stopped: print(f"[stopped: the limit for {stopped} was reached]")
sys.exit(code if 0 <= code < 256 else 1)
