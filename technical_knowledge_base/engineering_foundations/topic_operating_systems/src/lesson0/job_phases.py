"""Lesson 0, section 7: the job (world/job/train.py, 150 steps) from start to exit, in five phases, cut at the same printed lines in both kinds of run.
Counts: one run under strace, every system call of all its processes. Times: 21 runs without strace, medians. 'calls' is 'count' with the names of the training part's calls, by process. Run in a container: see run_all.sh"""
import collections, json, os, re, resource, statistics, subprocess, sys, time
os.makedirs('/tmp/job', exist_ok=True)
subprocess.run([sys.executable, 'make_data.py', '/tmp/job/data.bin'], check=True)
JOB = [sys.executable, 'train.py', '150']
FILES = 'openat open read pread64 write pwrite64 writev readv close lseek newfstatat fstat stat lstat statx access faccessat faccessat2 readlink readlinkat getdents64 getcwd rename unlink unlinkat mkdir fsync fdatasync ftruncate fcntl ioctl dup dup2 dup3 pipe pipe2 umask flock statfs fstatfs fadvise64 copy_file_range link symlink chmod fchmod'.split()
MEMORY = 'mmap munmap mprotect brk madvise mremap mincore msync shmget'.split()
START = 'clone clone3 fork vfork execve exit exit_group wait4 waitid'.split()
WAIT = 'futex poll ppoll epoll_wait epoll_pwait select pselect6 nanosleep clock_nanosleep'.split()
kind = {n: k for k, L in dict(files=FILES, memory=MEMORY, processes=START, waiting=WAIT).items() for n in L}
MARKS = [('trainer is process', 'write'), ('worker 0 is process', 'write'), ('step 150 loss', 'write'), ('finished at step', 'write')]
NAMES = ['start', 'workers', 'steps', 'save', 'end']
if sys.argv[1] in ('count', 'calls'):
    subprocess.run(['strace', '-f', '-qq', '-s', '200', '-o', '/tmp/trace'] + JOB, check=True, stdout=subprocess.DEVNULL)
    phase, out, other = 0, [collections.Counter() for _ in NAMES], collections.Counter()
    names, opened, first = {}, collections.Counter(), None
    for line in open('/tmp/trace', errors='replace'):
        r = re.match(r'(\d+) +<\.\.\. openat resumed>.*= \d+$', line)   # an open that another process interrupted in the trace: its result comes on a line of its own
        if r: out[phase]['files opened'] += 1; opened['(interrupted lines)'] += phase == 2
        m = re.match(r'(\d+) +(\w+)\(', line)
        if not m: continue                                     # a signal, an exit, or the second half of a call
        c = out[phase]; c['calls'] += 1; k = kind.get(m[2], 'other'); c[k] += 1
        if k == 'other': other[m[2]] += 1
        first = first or m[1]
        if phase == 2:
            names.setdefault('trainer' if m[1] == first else 'other processes and threads', collections.Counter())[m[2]] += 1
            if m[2] == 'openat' and re.search(r'= \d+$', line): opened[re.sub(r'(torch_|pymp-|/)[\w-]*\d[\w-]*', r'\1*', line.split('"')[1])] += 1
        if m[2] == 'openat' and re.search(r'= \d+$', line): c['files opened'] += 1
        if m[2] in ('clone', 'clone3'): c['threads started' if 'CLONE_THREAD' in line else 'processes started'] += 1
        if m[2] in ('fsync', 'mmap', 'rename'): c['call ' + m[2]] += 1
        if phase < 4 and MARKS[phase][0] in line and m[2] == MARKS[phase][1]: phase += 1
    for n, c in zip(NAMES, out): print(n, json.dumps(c))
    print('all', sum(c['calls'] for c in out), 'other:', dict(other.most_common(12)))
    if sys.argv[1] == 'calls':
        for who, c in names.items(): print('training part,', who, sum(c.values()), json.dumps(dict(c.most_common(16))))
        print('training part, opened:', json.dumps(dict(opened.most_common(12))))
elif sys.argv[1] == 'end':                                      # how much of the last part is tidying up: as it is, and with os._exit(0), which leaves at once
    code = open('train.py').read(); open('train_exit.py', 'w').write(code + '\nos._exit(0)\n')
    for name in ('train.py', 'train_exit.py'):
        t = []
        for _ in range(21):
            p = subprocess.Popen([sys.executable, name, '150'], stdout=subprocess.PIPE, text=True)
            for line in p.stdout:
                if line.startswith('finished'): start = time.perf_counter()
            assert p.wait() == 0; t.append(time.perf_counter() - start)
        print(name, f'{statistics.median(t)*1000:.0f} ms ({min(t)*1000:.0f} to {max(t)*1000:.0f}), median of {len(t)} runs')
else:
    subprocess.run(JOB, check=True, stdout=subprocess.DEVNULL)  # once, so that every file is already in memory
    rows, use = [], []
    for _ in range(int(sys.argv[2])):
        u = resource.getrusage(resource.RUSAGE_CHILDREN); t = [time.perf_counter()]
        p = subprocess.Popen(JOB, stdout=subprocess.PIPE, text=True); seen = {}
        for line in p.stdout: seen.setdefault(line.split(' is')[0].split(' loss')[0].split(' at')[0], time.perf_counter())
        assert p.wait() == 0; end = time.perf_counter(); v = resource.getrusage(resource.RUSAGE_CHILDREN)
        t += [seen['trainer'], min(seen['worker 0'], seen['worker 1']), seen['step 150'], seen['finished'], end]
        rows.append([b - a for a, b in zip(t, t[1:])] + [end - t[0]])
        use.append([v.ru_utime - u.ru_utime + v.ru_stime - u.ru_stime, v.ru_minflt - u.ru_minflt, v.ru_majflt - u.ru_majflt, v.ru_nvcsw - u.ru_nvcsw, v.ru_nivcsw - u.ru_nivcsw])
    ms = lambda c: f'{statistics.median(c)*1000:.0f} ms ({min(c)*1000:.0f} to {max(c)*1000:.0f})'
    for n, c in zip(['start', 'workers', 'steps', 'save', 'end', 'whole'], zip(*rows)): print(n, ms(c))
    for n, c in zip(['CPU seconds', 'minor faults', 'major faults', 'voluntary switches', 'forced switches'], zip(*use)): print(n, round(statistics.median(c), 2), f'({min(c):.6g} to {max(c):.6g})')
