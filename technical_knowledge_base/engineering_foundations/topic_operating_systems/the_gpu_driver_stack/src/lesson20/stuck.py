# In the lab's virtual machine, as root: a process that waits inside the kernel for something that does not come.
# A file system is frozen (fsfreeze: the kernel keeps every write to it waiting until it is thawed).
import os, signal, subprocess as S, time
sh = lambda c: S.run(c, shell=True, check=True, stdout=S.DEVNULL, stderr=S.DEVNULL)
sh("mkfs.ext4 -q -F /dev/vdb; mkdir -p /mnt/d; mount /dev/vdb /mnt/d")
def look(p, what):
    try: s = open(f"/proc/{p.pid}/status").read()
    except FileNotFoundError: print(f"{what:34} | gone"); return
    st = s.split("State:")[1].split("\n")[0].strip(); w = open(f"/proc/{p.pid}/wchan").read()
    pend = [int(l.split()[1], 16) for l in s.split("\n") if l[:6] in ("SigPnd", "ShdPnd")]
    print(f"{what:34} | {st} | {w} | KILL waiting to be noticed: {'yes' if any(x >> 8 & 1 for x in pend) else 'no'}")
def trial(name, code):
    print("==", name); p = S.Popen(["python3", "-c", code]); time.sleep(1); look(p, "after 1 s")
    p.send_signal(signal.SIGKILL); time.sleep(.2); r = p.poll(); 
    if r is not None: print(f"{'0.2 s after KILL':34} | ended by signal {-r}"); return p
    look(p, "0.2 s after KILL"); time.sleep(5); p.poll(); look(p, "5 s after KILL"); return p
trial("sleeper: time.sleep(1000)", "import time; time.sleep(1000)")
sh("fsfreeze -f /mnt/d")
p = trial("writer: opens a new file on the frozen file system", "open('/mnt/d/x', 'w')")
print("thaw"); sh("fsfreeze -u /mnt/d"); print(f"{'after the thaw':34} | ended by signal {-p.wait()}")
