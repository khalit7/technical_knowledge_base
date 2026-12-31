"""Lesson 21, broken job 4: "the job was restarted and cannot read its checkpoint." WRONG on purpose: the new checkpoint is written over the old one, and the job is killed during it.
Cause in part 5. What tells: the size of the file. Cure: write beside, fsync, rename.
RUN: box -- python3 b4_half_a_checkpoint.py"""
import os, subprocess, sys

JOB = '''
import os, signal, sys, torch
class Killed:                                            # a file whose program is killed after 3 MB (stands for bad luck)
    def __init__(self, f): self.f, self.n = f, 0
    def write(self, b): self.n += len(b); self.f.write(b); self.f.flush(); self.n > 3_000_000 and os.kill(os.getpid(), signal.SIGKILL)
    def flush(self): self.f.flush()
model = {f"layer {i}": torch.ones(250_000) for i in range(10)}
way = sys.argv[1]
torch.save(model, "/tmp/ckpt.pt"); print("old checkpoint:", os.path.getsize("/tmp/ckpt.pt"), "bytes", flush=True)
with open("/tmp/ckpt.pt" + (".tmp" if way == "beside" else ""), "wb") as f: torch.save(model, Killed(f))
'''
for way in ('over the old one', 'beside'):
    print('--', way, flush=True)
    r = subprocess.run([sys.executable, '-c', JOB, way]); print('   killed during the save, exit code', r.returncode, '; on the disk:', {n: os.path.getsize('/tmp/' + n) for n in sorted(os.listdir('/tmp')) if 'ckpt' in n}, flush=True)
    r = subprocess.run([sys.executable, '-c', "import torch; print('   the restart reads', len(torch.load('/tmp/ckpt.pt')), 'layers')"], stderr=subprocess.PIPE, text=True)
    if r.returncode: print('   the restart:', r.stderr.strip().splitlines()[-1][:200], flush=True)
    [os.remove('/tmp/' + n) for n in os.listdir('/tmp') if 'ckpt' in n]
