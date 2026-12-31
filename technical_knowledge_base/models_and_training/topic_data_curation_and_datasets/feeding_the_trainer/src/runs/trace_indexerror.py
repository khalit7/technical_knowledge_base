"""Lesson 19: the full traceback of the IndexError seen in resume.py (StatefulDataLoader over datasets' default shuffle
buffer, 2 workers), to tell a bug from a design limit. Same data and k as resume.py. Writes work/indexerror_trace.txt.
usage: OMP_NUM_THREADS=2 nice -n 15 ~/kb_data/data/l19/venv/bin/python -B trace_indexerror.py"""
import os, traceback, torch
from torchdata.stateful_dataloader import StatefulDataLoader
import resume as R
torch.set_num_threads(1)
mk = lambda: StatefulDataLoader(R.hf("default"), batch_size=R.BS, num_workers=2)
dl = mk(); it = iter(dl); got = 0
while got < R.K: got += len(next(it)["id"])
st = dl.state_dict()
out = []
try:
    dl2 = mk(); dl2.load_state_dict(st); n = sum(len(b["id"]) for b in dl2); out.append(f"resumed, read {n}")
except Exception:
    out.append(traceback.format_exc())
# the shape of the saved state per worker
ws = st.get("_snapshot", {}).get("_worker_snapshots", {})
for k, v in ws.items():
    ds = v.get("dataset_state") or v.get("fetcher_state", {}).get("dataset_iter_state")
    out.append(f"worker {k}: {str(ds)[:600]}")
open(os.path.expanduser("~/kb_data/data/l19/work/indexerror_trace.txt"), "w").write("\n".join(out))
print("\n".join(out)[-6000:])
