"""Starts the program named on the command line and prints, after each of its lines, the memory that belongs to worker 0 alone, to the trainer alone, and the group's own data."""
import subprocess, sys

def own(pid):
    return sum(int(l.split()[1]) * 1024 for l in open(f'/proc/{pid}/smaps_rollup') if l.startswith('Private')) / 1e6

job = subprocess.Popen([sys.executable, sys.argv[1]], stdout=subprocess.PIPE, text=True)
for line in job.stdout:
    kids = open(f'/proc/{job.pid}/task/{job.pid}/children').read().split()
    stat = dict(l.split() for l in open('/sys/fs/cgroup/memory.stat'))
    print(line.strip(), '| each worker', *[f'{own(k):.0f}' for k in kids], '| trainer', f'{own(job.pid):.0f}', '| group own data', f'{int(stat["anon"]) / 1e6:.0f} MB', flush=True)
print('exit code', job.wait())
