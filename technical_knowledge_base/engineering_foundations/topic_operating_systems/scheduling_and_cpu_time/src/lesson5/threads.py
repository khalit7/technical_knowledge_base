"""A PyTorch process that computes with 4 threads: which of them do renice, taskset and sched_setaffinity reach? usage: threads.py CPU,CPU,..."""
import os, subprocess, sys, threading, time
os.sched_setaffinity(0, set(map(int, sys.argv[1].split(',')))); import torch
torch.set_num_threads(4); x = torch.rand(1500, 1500); go = True
def work():
    while go: x @ x
T = threading.Thread(target=work); T.start(); time.sleep(1); pid = os.getpid(); C = sys.argv[1].split(',')[0]
def show(what):
    t = sorted(map(int, os.listdir('/proc/self/task'))); print(f'{what:42} nice of each thread {[os.getpriority(os.PRIO_PROCESS, i) for i in t]}   CPUs allowed {[len(os.sched_getaffinity(i)) for i in t]}', flush=True)
sh = lambda c: subprocess.run(c, shell=True, stdout=subprocess.DEVNULL, check=True)
show('at the start'); sh(f'renice -n 5 -p {pid}'); show('renice -n 5 -p PID'); sh(f'renice -n 5 -p $(ls /proc/{pid}/task)'); show('renice -n 5 -p $(ls /proc/PID/task)')
sh(f'taskset -cp {C} {pid}'); show('taskset -cp CPU PID'); sh(f'taskset -acp {C} {pid}'); show('taskset -acp CPU PID')
a = [int(open(f'/proc/self/task/{i}/schedstat').read().split()[1]) for i in sorted(map(int, os.listdir('/proc/self/task')))]; print('/proc/PID/schedstat, ready:', open('/proc/self/schedstat').read().split()[1], '; each thread:', a); go = False; T.join()
