"""Without any model: the prefix puts a line into the box; the hook lets nothing else through."""
import json, os, pathlib, subprocess, sys, tempfile, call
tmp = pathlib.Path(tempfile.mkdtemp(prefix="kiosk_")); p = call.project(call.SETUPS["check"], tmp)
line = f"eval {call.shlex.quote(call.CHECK[0])} < /dev/null && pwd -P >| /tmp/claude-1/cwd-x"; r = subprocess.run([tmp / "box.sh", line], capture_output=True, text=True, cwd=p); print(r.returncode, r.stdout, r.stderr); assert "kiosk" in r.stdout and pathlib.Path.home().name not in r.stdout and "unreachable" in r.stdout
def gate(**a): return subprocess.run([sys.executable, "-B", call.HERE / "gate.py", p, "Bash"], input=json.dumps({"tool_name": "Bash", "tool_input": a}), capture_output=True, text=True, env=os.environ | {"CLAUDE_CODE_SHELL_PREFIX": "x"}).stdout
assert gate(command=call.CHECK[0]) == "" and "deny" in gate(command="ls") and "deny" in gate(command=call.CHECK[0], run_in_background=True); print("passed")
