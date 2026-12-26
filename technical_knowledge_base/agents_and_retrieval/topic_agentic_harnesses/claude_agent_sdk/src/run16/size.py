"""How much memory does the program claude take for one small session? The highest value of its resident memory (VmHWM), five sessions of mend.py with the stand-in for the model. Writes OUT/size.json"""
import json, shutil, threading, time
from stand import MEND, OUT, room, run
out = []
for i in range(5):
    tmp, p = room(); wire = OUT / "size.wire"; wire.unlink(missing_ok=True); high = [0]; over = threading.Event()
    def watch():
        while not over.wait(0.02):
            try:
                pid = next(json.loads(x)["line"] for x in open(wire) if '"pid"' in x); high[0] = max(high[0], int(next(l for l in open(f"/proc/{pid}/status") if l.startswith("VmHWM")).split()[1]))
            except (OSError, StopIteration, ValueError): pass
    t = threading.Thread(target=watch); t.start(); run("mend.py", MEND, tmp, p, wire); over.set(); t.join(); out.append(high[0]); shutil.rmtree(tmp)
json.dump({"highest_resident_KiB": out}, open(OUT / "size.json", "w")); print(out)
