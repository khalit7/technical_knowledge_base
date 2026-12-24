"""What anomaly mode costs: one forward and backward pass of the small GPT (../../src/model) on the CPU, 4 threads. Rough: medians of 40, in turns, on a computer that
did other work too. Writes anomaly_time.json; not part of measure.py, because times differ from run to run.   python -B lesson10/anomaly_time.py"""
import json, os, statistics, sys, time, warnings
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/../../../src/model'); os.environ['CUDA_VISIBLE_DEVICES'] = ''; sys.dont_write_bytecode = True
import torch
from model import GPTConfig, make_model, get_batch
torch.set_num_threads(4); warnings.simplefilter('ignore'); cfg = GPTConfig(); m = make_model(cfg); x, y = get_batch(cfg, step=0)
def once(on, check):
    t = time.perf_counter()
    with torch.autograd.set_detect_anomaly(on, check_nan=check): m(x, y)[1].backward()
    return (time.perf_counter() - t) * 1000
modes = {'off': (False, True), 'on': (True, True), 'on, check_nan=False': (True, False)}; [once(False, True) for _ in range(5)]; R = {k: [] for k in modes}
for _ in range(40):
    for k, a in modes.items(): R[k].append(once(*a))
out = {'torch': torch.__version__, 'ms, median of 40': {k: round(statistics.median(v), 1) for k, v in R.items()}}; json.dump(out, open(H + '/anomaly_time.json', 'w'), indent=1); print(out)
