"""Lesson 7: how many CPUs does this process see, and how many may it use? A container with a limit of 2 CPUs.
RUN: box -c 2 -- python3 s07_which_cpus.py"""
import os
import torch

quota, period = open('/sys/fs/cgroup/cpu.max').read().split()
print('os.cpu_count()               ', os.cpu_count(), '  the CPUs of the machine')
print('os.process_cpu_count()       ', os.process_cpu_count(), '  the CPUs it may be put on (Python 3.13 and later)')
print('len(os.sched_getaffinity(0)) ', len(os.sched_getaffinity(0)), '  the same, in every Python 3')
print('torch.get_num_threads()      ', torch.get_num_threads(), '  what PyTorch chose')
print('/sys/fs/cgroup/cpu.max       ', quota, period, f'  the limit: {int(quota) // 1000} ms of CPU time in every {int(period) // 1000} ms = {int(quota) / int(period):g} CPUs')
