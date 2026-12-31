"""One process looked at from outside, before and after it becomes another program."""
import os, time
def show(when):
    s = dict(l.split(":", 1) for l in open(f"/proc/{p}/status"))
    print(when, *(k + "=" + " ".join(s[k].split()) for k in ("Name", "Pid", "PPid", "VmRSS", "Threads")), "open=" + ",".join(sorted(os.listdir(f"/proc/{p}/fd"))), "folder=" + os.readlink(f"/proc/{p}/cwd"))
r, w = os.pipe(); me = os.getpid(); print("trainer", me)
p = os.fork()
if p == 0:
    os.close(w); os.chdir("/tmp"); f = open("/etc/hostname"); os.dup2(f.fileno(), 7)   # 7 stays open, the number that Python chose is closed
    print("worker 0 has open", f.fileno(), "(opened by Python) and 7 (a copy without the mark)", flush=True); os.read(r, 1); os.execvp("sleep", ["sleep", "2"])
os.close(r); time.sleep(.3); show("before"); os.write(w, b"x"); time.sleep(.3); show("after "); os.wait()
