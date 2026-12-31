"""Recompute every derived number on the scheduling page from its formula and the recorded outputs in raw/.
Writes recompute.txt; check_embed.py compares the page's prose against these values."""
import math, re, statistics as st, pathlib

WEIGHT = {0: 1024, 5: 335}  # sched_prio_to_weight, kernel/sched/core.c v5.10 line 8457

R = pathlib.Path("raw"); out = []
def say(k, v): out.append(f"{k} = {v}")

# --- weights ---
say("weight ratio nice0/nice5", round(WEIGHT[0] / WEIGHT[5], 3))

# --- /proc/PID/sched: vruntime and CPU time ---
v = (R / "vrun.txt").read_text()
rows = [l for l in v.splitlines() if l.startswith("t_ms")]
def grab(line, name, key): return float(re.search(rf"{name} vr ([\d.]+) exec ([\d.]+)", line).group(1 if key == "vr" else 2))
first, last = rows[0], rows[-1]
d0 = grab(last, "nice0", "exec") - grab(first, "nice0", "exec"); d5 = grab(last, "nice5", "exec") - grab(first, "nice5", "exec")
ds = grab(last, "sleeper", "exec") - grab(first, "sleeper", "exec")
say("vrun window (ms)", re.search(r"t_ms (\d+)", last).group(1))
say("exec gained nice0, nice5, sleeper (ms)", f"{d0:.1f}, {d5:.1f}, {ds:.1f}")
say("exec ratio nice0/nice5 measured", round(d0 / d5, 3))
gap = [max(grab(r, n, "vr") for n in ("nice0", "nice5")) - min(grab(r, n, "vr") for n in ("nice0", "nice5")) for r in rows]
say("max vruntime gap between the two busy loops (ms)", round(max(gap), 2))
lag = [min(grab(r, n, "vr") for n in ("nice0", "nice5")) - grab(r, "sleeper", "vr") for r in rows]
say("sleeper vruntime behind the busy loops, median (ms)", round(st.median(lag), 1))

# --- context switches ---
c = (R / "ctx.txt").read_text()
ps = [float(x) for x in re.findall(r"ctx_pipe .* per_switch_us ([\d.]+)", c)]
fs = [float(x) for x in re.findall(r"ctx_futex .* per_switch_us ([\d.]+)", c)]
say("process switch us min, median, max", f"{min(ps):.2f}, {st.median(ps):.2f}, {max(ps):.2f}")
say("thread switch us min, median, max", f"{min(fs):.2f}, {st.median(fs):.2f}, {max(fs):.2f}")
ys = [(float(a), int(b)) for a, b in re.findall(r"ctx_yield n 200000 .* us_per_yield_pair ([\d.]+) .* switches_of_this_process (\d+)", c)]
say("sched_yield calls that switched (%)", ", ".join(f"{b / 200000 * 100:.0f}" for _, b in ys))
sp = [float(x) for x in re.findall(r"xcpu_spin .* one_way_us ([\d.]+)", c)]
say("cache-line hand-off one way ns min-max", f"{min(sp) * 1000:.0f}-{max(sp) * 1000:.0f}")
sec = c.split("### cross-CPU pipe ping-pong, a nice 19")
idle = [float(x) for x in re.findall(r"xcpu_pipe .* one_way_us ([\d.]+)", sec[0])]
busy = [float(x) for x in re.findall(r"xcpu_pipe .* one_way_us ([\d.]+)", sec[1])]
say("cross-CPU wake one way us, idle CPUs", f"{min(idle):.1f}-{max(idle):.1f}")
say("cross-CPU wake one way us, busy CPUs", f"{min(busy):.1f}-{max(busy):.1f}")
say("cross-CPU idle wake vs process switch (x, medians)", round(st.median(idle) / st.median(ps)))

# --- wake-up latency ---
w = (R / "wake.txt").read_text()
for blk in w.split("### ")[1:]:
    name = blk.splitlines()[0].strip(); m = re.search(r"p50_us ([\d.]+) .*p99_us ([\d.]+) max_us ([\d.]+)", blk)
    if m: say(f"wake {name} p50/p99/max us", f"{m.group(1)}/{m.group(2)}/{m.group(3)}")

# --- throttling ---
t = (R / "throttle.txt").read_text()
for blk in t.split("### host:")[1:]:
    head = blk.splitlines()[0].strip(); thr = re.findall(r"^thread \d+ cpu_ms ([\d.]+) gaps \d+ gap_ms ([\d.]+) max_gap_ms ([\d.]+)", blk, re.M)
    cm = re.search(r"cpu.max (\d+) (\d+) threads (\d+)", blk); q, p, n = int(cm.group(1)), int(cm.group(2)), int(cm.group(3))
    burn = q / n / 1000  # ms of wall time for n threads to use the quota
    stall = max(0, p / 1000 - burn) if n * p > q else 0
    s0 = dict(re.findall(r"(\w+) (\d+)", blk.split("cpu.stat before:")[1].splitlines()[0]))
    s1 = dict(re.findall(r"(\w+) (\d+)", blk.split("cpu.stat after:")[1].splitlines()[0]))
    say(f"throttle [{head}] predicted stall per period (ms)", round(stall, 1))
    say(f"throttle [{head}] measured max gap per thread (ms)", ", ".join(x[2] for x in thr))
    say(f"throttle [{head}] cpu ms total", round(sum(float(x[0]) for x in thr)))
    say(f"throttle [{head}] nr_periods, nr_throttled, throttled_ms",
        f"{int(s1['nr_periods']) - int(s0['nr_periods'])}, {int(s1['nr_throttled']) - int(s0['nr_throttled'])}, {(int(s1['throttled_usec']) - int(s0['throttled_usec'])) / 1000:.0f}")

# --- cpu.weight ---
say("shares 1024 -> weight (runc 1.1 linear)", 1 + ((1024 - 2) * 9999) // 262142)  # runc v1.1.2 utils.go line 423
wt = (R / "weight.txt").read_text()
alone = float(re.search(r"alone: .*median_ms ([\d.]+)", wt).group(1))
n39 = float(re.search(r"neighbour weight 39: .*median_ms ([\d.]+)", wt).group(1))
n5 = float(re.search(r"neighbour weight 5: .*median_ms ([\d.]+)", wt).group(1))
say("step alone, with weight-39 neighbour, with weight-5 neighbour (ms)", f"{alone}, {n39}, {n5}")

# --- load average: kernel fixed point (include/linux/sched/loadavg.h) ---
FSHIFT, FIXED_1, EXP_1 = 11, 1 << 11, 1884
def calc_load(load, exp, active):
    newload = load * exp + active * (FIXED_1 - exp)
    if active >= load: newload += FIXED_1 - 1
    return newload // FIXED_1
x = 0
for i in range(12): x = calc_load(x, EXP_1, 3 * FIXED_1)
say("1-min load from 3 constant tasks after 60 s (12 updates)", round(x / FIXED_1, 2))
say("same, continuous formula 3(1-e^-1)", round(3 * (1 - math.exp(-1)), 2))
say("EXP_1 = FIXED_1/e^(5/60)", round(FIXED_1 / math.exp(5 / 60)))

pathlib.Path("recompute.txt").write_text("\n".join(out) + "\n"); print("\n".join(out))
