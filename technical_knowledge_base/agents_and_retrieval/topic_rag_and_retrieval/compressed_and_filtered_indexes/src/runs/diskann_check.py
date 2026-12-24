"""The official DiskANN (diskannpy 0.7.0, MIT) on the same million: does it need about as many reads as counted in walk.cpp? Its own graph (Vamana, degree 32, list 100), a code budget of 48 MB (it takes 47 bytes a vector); reads counted by the system: /proc/self/io, read_bytes (DiskANN opens its file past the page cache).
Writes out/diskann.json.   usage: ~/kb_data/rag/l6/venv311/bin/python -B diskann_check.py"""
import json, os, time, numpy as np, diskannpy as dap
HERE = os.path.dirname(os.path.abspath(__file__)); L5 = os.path.expanduser(os.environ.get('L5', '~/kb_data/rag/l5')); L6 = os.path.expanduser(os.environ.get('L6', '~/kb_data/rag/l6')); N, D = 1_000_000, 384; T = np.load(f'{L5}/truth_1000000.npy')[:1000, :10]; Q = np.fromfile(f'{L5}/queries.f32', np.float32, 1000 * D).reshape(-1, D); d = f'{L6}/diskann'; os.makedirs(d, exist_ok=True); out = dict(version='diskannpy 0.7.0', settings='degree 32, build list 100, 47-byte codes, l2 on unit vectors')
if not os.path.exists(f'{d}/ann_disk.index'):
    X = np.fromfile(f'{L5}/docs.f32', np.float32).reshape(N, D); t = time.time(); dap.build_disk_index(X, 'l2', d, 100, 32, 48 * N / 2 ** 30, 16.0, 4, 0, index_prefix='ann'); out['build_s'] = round(time.time() - t, 1); json.dump(out['build_s'], open(f'{d}/build_s.json', 'w')); del X
out['files'] = {f: os.path.getsize(f'{d}/{f}') for f in sorted(os.listdir(d))}; ix = dap.StaticDiskIndex(d, 4, 0, index_prefix='ann')   # 4 threads: with 1, this version waits for ever; questions go one at a time all the same
io = lambda: int([l for l in open('/proc/self/io') if l.startswith('read_bytes')][0].split()[1]); out['runs'] = []
for L in (20, 40, 80, 120, 160, 240):
    for beam in (1, 4):
        a = io(); ms = []; hit = 0
        for i in range(1000): t = time.perf_counter(); r = ix.search(Q[i], 10, L, beam).identifiers; ms.append((time.perf_counter() - t) * 1e3); hit += len(set(int(v) for v in r) & set(T[i]))
        w = dict(L=L, beam=beam, recall=hit / 10000, kb_read=round((io() - a) / 1000 / 1024, 1), reads_4k=round((io() - a) / 1000 / 4096, 1), ms_median=round(float(np.median(ms)), 2), ms_p95=round(float(np.percentile(ms, 95)), 2)); out['runs'].append(w); print(w, flush=True); json.dump(out, open(f'{HERE}/out/diskann.json', 'w'), indent=1)
print(out['files'])
