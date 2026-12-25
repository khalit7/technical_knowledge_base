"""steady.py <batch> <width> <steps per block> <versions, comma> [cold]: eager and compiled versions of the small GPT in turns, inside one run.
Prints one JSON line: first three steps, then the median, lowest and highest of 7 blocks, ms for a step; losses; load average; the other card's use."""
import json, os, random, statistics as S, subprocess, sys, time, torch
from model import GPTConfig, get_batch, make_model
torch.set_num_threads(4); B, W, N = map(int, sys.argv[1:4]); names = sys.argv[4].split(','); d = 'cuda' if torch.cuda.is_available() else 'cpu'
wait = torch.cuda.synchronize if d == 'cuda' else (lambda: None)
cfg = GPTConfig(batch_size=B, d_model=W, n_head=W // 64); data = [get_batch(cfg, i, d) for i in range(20)]
def other():
    try: return subprocess.run(['nvidia-smi', '--query-gpu=utilization.gpu', '--format=csv,noheader,nounits'], capture_output=True, text=True).stdout.split()[1:]
    except Exception: return []
def step(f, opt, i):
    x, y = data[i % 20]; _, loss = f(x, y); loss.backward(); opt.step(); opt.zero_grad(); return loss.detach()
R = {'batch': B, 'width': W, 'device': d, 'load before': os.getloadavg()[0], 'other card': other()}; V = {}
for m in names:
    model = make_model(cfg, d); opt = torch.optim.AdamW(model.parameters(), lr=6e-4)
    f = model if m == 'eager' else torch.compile(model, mode=None if m == 'default' else m); t = []; L = []
    for i in range(6):
        wait(); a = time.perf_counter(); l = step(f, opt, i); wait(); t.append(round(1e3 * (time.perf_counter() - a), 2)); L.append(l.item())
    V[m] = (f, opt, []); R[m] = {'first steps': t, 'losses': L}
for r in range(8):
    order = list(V); random.Random(r).shuffle(order)
    for m in order:
        f, opt, T = V[m]; [step(f, opt, i) for i in range(5)]; wait(); a = time.perf_counter(); [step(f, opt, i) for i in range(N)]; wait()
        if r: T.append(1e3 * (time.perf_counter() - a) / N)
for m in V: T = V[m][2]; R[m]['steady'] = [round(v, 3) for v in (S.median(T), min(T), max(T))]
R['load after'] = os.getloadavg()[0]; print('JSON ' + json.dumps(R))
