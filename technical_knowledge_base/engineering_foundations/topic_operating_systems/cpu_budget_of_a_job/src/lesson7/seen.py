"""What each asks for and what it gets: one line of numbers per place. numpy is pip's (OpenBLAS); its threads exist right after the import."""
import os, subprocess
def threads(): return len(os.listdir('/proc/self/task'))
import numpy; n = threads()
import torch
f = '/sys/fs/cgroup/cpu.max'; q = open(f).read().strip() if os.path.exists(f) else 'none'
nproc = subprocess.run(['nproc'], capture_output=True, text=True).stdout.strip()
print(f"os.cpu_count {os.cpu_count()} os.process_cpu_count {os.process_cpu_count()} affinity {len(os.sched_getaffinity(0))} nproc {nproc} numpy {n} torch {torch.get_num_threads()} torch-inter {torch.get_num_interop_threads()} cpu.max {q} versions torch {torch.__version__} numpy {numpy.__version__}")
