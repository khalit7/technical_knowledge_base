"""One program for 3 s, busy or mostly asleep: its two counters of switches, its time on a CPU and its time in the queue. usage: switches.py NAME busy|waits"""
import sys, time

def counts():
    lines = open("/proc/self/status").read().splitlines()
    return [int(l.split()[1]) for l in lines if "ctxt_switches" in l] + [int(x) / 1e9 for x in open("/proc/self/schedstat").read().split()[:2]]

before = counts()
end = time.perf_counter() + 3
while time.perf_counter() < end:
    if sys.argv[2] == "waits":
        time.sleep(0.01)
v, f, ran, ready = (a - b for a, b in zip(counts(), before))
print(f"{sys.argv[1]:9} voluntary {v:4}   forced {f:4}   ran {ran:.3f} s   ready {ready:.3f} s")
