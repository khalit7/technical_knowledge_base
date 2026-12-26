#!/usr/bin/env python3
"""Stand-in for the program claude: starts the real one (REAL_CLI) and copies every line on its way to WIRE_LOG. It also stops the run if the first event shows anything of this machine."""
import json, os, subprocess, sys, threading, time
real, log, args = os.environ["REAL_CLI"], os.environ["WIRE_LOG"], sys.argv[1:]
if args[:1] in (["-v"], ["--version"]): os.execv(real, [real] + args)
t0, lock, f = time.time(), threading.Lock(), open(log, "a")
def w(d, line):
    with lock: f.write(json.dumps({"t": round(time.time() - t0, 3), "dir": d, "line": line}) + "\n"); f.flush()
w("argv", json.dumps(args)); p = subprocess.Popen([real] + args, stdin=subprocess.PIPE, stdout=subprocess.PIPE, bufsize=0); w("pid", str(p.pid))
def down():
    for line in sys.stdin.buffer:
        w("in", line.decode("utf-8", "replace").rstrip("\n"))
        try: p.stdin.write(line); p.stdin.flush()
        except BrokenPipeError: break
    try: p.stdin.close()
    except OSError: pass
threading.Thread(target=down, daemon=True).start()
for line in p.stdout:
    w("out", line.decode("utf-8", "replace").rstrip("\n"))
    if b'"subtype":"init"' in line and not os.environ.get("STAND_IN"):
        e = json.loads(line); bad = [s["name"] for s in e.get("mcp_servers") or [] if s["name"] != "kiosk"] + list(e.get("memory_paths") or []) + [x for x in e.get("plugins") or [] if x.get("path") != "builtin"] + [t for t in e.get("tools") or [] if t == "Bash"]
        if bad: w("bad", json.dumps(bad)); p.terminate(); sys.exit(3)
    sys.stdout.buffer.write(line); sys.stdout.buffer.flush()
sys.exit(p.wait())
