import os

def cpu_budget():
    cpus = len(os.sched_getaffinity(0))          # the CPUs we may be put on
    try:
        limit, period = open("/sys/fs/cgroup/cpu.max").read().split()
        if limit != "max":                       # "max" means: no limit
            cpus = min(cpus, int(limit) / int(period))
    except FileNotFoundError:                    # not in a container
        pass
    return cpus

print("CPUs of the machine:", os.cpu_count())
print("CPUs we may use:    ", cpu_budget())
