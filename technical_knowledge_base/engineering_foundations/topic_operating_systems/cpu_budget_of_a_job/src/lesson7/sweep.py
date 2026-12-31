"""One training loop (the model of wide.py) with N threads: steps per second, CPU time, periods with a stop, one step's middle and slowest time.  sweep.py threads [steps]"""
import sys, time, os, torch
N = int(sys.argv[2]) if len(sys.argv) > 2 else 100; torch.set_num_threads(int(sys.argv[1]))
stat = lambda: {k: int(v) for k, v in (l.split() for l in open('/sys/fs/cgroup/cpu.stat'))}
L, R = torch.nn.Linear, torch.nn.ReLU
model = torch.nn.Sequential(L(1000, 1000), R(), L(1000, 1000), R(), L(1000, 10)); optimizer = torch.optim.SGD(model.parameters(), lr=0.01)
features, labels = torch.randn(256, 1000), torch.randint(10, (256,)); took = []
for step in range(N + 10):
    if step == 10: a, start = stat(), time.perf_counter()
    t = time.perf_counter(); loss = torch.nn.functional.cross_entropy(model(features), labels); optimizer.zero_grad(); loss.backward(); optimizer.step(); took.append(1000 * (time.perf_counter() - t))
clock = time.perf_counter() - start; b = stat(); d = {k: b[k] - a[k] for k in a}; took = sorted(took[10:])
print(f"threads {sys.argv[1]} waiting {os.environ.get('OMP_WAIT_POLICY', 'default')}: {N} steps in {clock:.2f} s, {N / clock:.1f} steps/s, CPU {d['usage_usec'] / 1e6:.2f} s, stopped {d['nr_throttled']} of {d['nr_periods']}, step middle {took[N // 2]:.1f} ms, slowest {took[-1]:.0f} ms", flush=True)
