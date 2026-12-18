"""run_cpu.py: lesson 1's multiply-add ladder on the bench's CPU (Ryzen 9 9950X). CPU only: no GPU, no bench lock.

  nice -n 15 python3 run_cpu.py        # about 1.5 minutes
Compiles fma_cpu.c (gcc -O2 -mavx512f -mfma -pthread, into a temporary folder), then runs it for:
  chains   1 thread, scalar (1 lane) and 512-bit vector (16 lanes), 1 to 16 independent chains of multiply-adds
  cores    1, 2, 4 and 8 threads, vector, 12 chains each, pinned one per physical core (logical CPUs 0 to 7, the
           first 8-core die; the world's m_cpu.py uses the same cores). At most 8 threads (resource-safety.md).
Each configuration: 5 repeats of about 0.4 s; while each runs, the cores' clock is read from /proc/cpuinfo every 50 ms.
Reported: the median multiply-adds per second and, divided by the median clock, multiply-adds per clock per core.
Writes ../runs/cpu_fma.json. The CPU's power is not read: its energy counter (RAPL) is readable only by root here.
"""
import json, os, statistics, subprocess, sys, tempfile, threading, time, datetime, platform

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "runs", "cpu_fma.json")
CHAINS = [1, 2, 3, 4, 6, 8, 10, 12, 16]
REPEATS, SECS = 5, 0.4


def mhz(cpus):
    v, cur = {}, None
    for line in open("/proc/cpuinfo"):
        if line.startswith("processor"):
            cur = int(line.split(":")[1])
        elif line.startswith("cpu MHz") and cur in cpus:
            v[cur] = float(line.split(":")[1])
    return statistics.median(v.values())


def run(binary, width, chains, threads):
    cpus = set(range(threads))
    reps = []
    for _ in range(REPEATS):
        clk, stop = [], threading.Event()

        def sample():
            time.sleep(0.05)
            while not stop.is_set():
                clk.append(mhz(cpus))
                time.sleep(0.05)
        th = threading.Thread(target=sample)
        th.start()
        p = subprocess.run(["taskset", "-c", ",".join(map(str, sorted(cpus))), binary, str(width), str(chains), str(threads), str(SECS)],
                           capture_output=True, text=True, check=True)
        stop.set(); th.join()
        r = json.loads(p.stdout)
        t = statistics.median(r["thread_s"])  # each thread's own time (they run side by side)
        reps.append({"fmas_per_s": r["fmas"] / threads / t * threads, "thread_s": r["thread_s"], "wall_s": r["wall_s"],
                     "mhz": statistics.median(clk) if clk else mhz(cpus), "fmas": r["fmas"]})
    rate = statistics.median(x["fmas_per_s"] for x in reps)
    clock = statistics.median(x["mhz"] for x in reps)
    rates = [x["fmas_per_s"] for x in reps]
    row = {"width": width, "chains": chains, "threads": threads, "repeats": REPEATS,
           "fmas_per_s_median": rate, "spread": (max(rates) - min(rates)) / rate, "core_mhz_median": clock,
           "fmas_per_clock_per_core": rate / threads / (clock * 1e6), "gflops": 2 * rate / 1e9, "reps": reps}
    print(f"width {width:2d} chains {chains:2d} threads {threads}: {rate/1e9:8.2f} G multiply-adds/s at {clock:.0f} MHz "
          f"= {row['fmas_per_clock_per_core']:.2f} per clock per core, spread {row['spread']:.3f}", flush=True)
    return row


def main():
    with tempfile.TemporaryDirectory() as td:
        b = os.path.join(td, "fma_cpu")
        subprocess.run(["gcc", "-O2", "-mavx512f", "-mfma", "-pthread", os.path.join(HERE, "fma_cpu.c"), "-o", b], check=True)
        gcc = subprocess.run(["gcc", "--version"], capture_output=True, text=True).stdout.splitlines()[0]
        rows = []
        for w in (1, 16):
            for c in CHAINS:
                rows.append(run(b, w, c, 1))
        for t in (2, 4, 8):
            rows.append(run(b, 16, 12, t))
    json.dump({"what": "chains of fp32 fused multiply-adds x = x * a + b on the 9950X: scalar (1 lane) and 512-bit (16 lanes), "
                       "1 to 16 independent chains, 1 to 8 threads pinned one per physical core; clock from /proc/cpuinfo",
               "date": datetime.datetime.now().isoformat(timespec="seconds"), "compiler": gcc,
               "flags": "-O2 -mavx512f -mfma -pthread", "kernel": platform.release(),
               "cpu": "AMD Ryzen 9 9950X, 16 cores / 32 threads, logical CPUs 0 to 7 used (one per physical core)",
               "power": "not read: the CPU's energy counter (RAPL, /sys/class/powercap) is readable only by root on the bench",
               "rows": rows}, open(OUT, "w"), indent=1)
    print("wrote", os.path.relpath(OUT))


if __name__ == "__main__":
    main()
