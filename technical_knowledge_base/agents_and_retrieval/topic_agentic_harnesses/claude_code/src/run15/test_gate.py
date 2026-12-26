"""Without any model: the hook, the box, the stop hook."""
import json, pathlib, subprocess, sys, tempfile
import call
from common import box
tmp = pathlib.Path(tempfile.mkdtemp(prefix="kiosk_")); p = call.project(call.SETUPS["main"], tmp); H = call.HERE
def gate(name, **a): 
    r = subprocess.run([sys.executable, "-B", H / "gate.py", p, "Read,Edit,Bash"], input=json.dumps({"tool_name": name, "tool_input": a}), capture_output=True, text=True); assert r.returncode == 0, r.stderr
    return json.loads(r.stdout or "{}").get("hookSpecificOutput", {})
print(gate("Read", file_path=str(p / "kiosk/money.py")), gate("Read", file_path="/etc/hostname"), gate("Read", file_path=str(p) + "/../settings.json"), gate("WebFetch", url="x"), sep="\n")
g = gate("Bash", command=f"cd {p} && pwd && hostname && ls ~ ; ls /home; python3 -m unittest 2>&1 | tail -3; echo x > {p}/new; exit 3"); r = subprocess.run(g["updatedInput"]["command"], shell=True, capture_output=True, text=True); print(g["permissionDecision"], r.returncode, r.stdout, r.stderr); assert (p / "new").exists() and r.returncode == 3 and "kiosk\n" in r.stdout
s = subprocess.run([sys.executable, "-B", H / "stop.py", p], input="{}", capture_output=True, text=True); print("stop", s.returncode, s.stderr[-200:])
