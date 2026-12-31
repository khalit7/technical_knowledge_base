"""Collects numbers.json: the by-hand facts (small_machine.py) and the main counts of the kept runs (runs/*.txt). Run after: bash stages/run.sh all"""
import json, os, re
import small_machine as M
H = os.path.dirname(os.path.realpath(__file__))


def got(name, pat, many=False):
    t = open(f'{H}/runs/{name}.txt').read(); m = re.findall(pat, t); assert m, (name, pat)
    n = lambda x: [n(y) for y in x] if isinstance(x, tuple) else (float(x) if '.' in x else int(x)) if re.fullmatch(r'-?[\d,]*\.?\d+', x) and (x := x.replace(',', '')) else x
    return [n(x) for x in m] if many else n(m[0])


def runs():
    r = {
     'lesson 0': {'CPU seconds of 3 (trainer, evaluator, notebook)': got('s00_three_programs', r'computed for ([\d.]+) s', 1), 'system calls of 150 steps': got('s00_job', r'traced: ([\d,]+) system'), 'processes and threads started': got('s00_job', r'processes started (\d+), threads started (\d+)'), 'calls and opened files before the first line': got('s00_job', r'printed: ([\d,]+) calls; files opened (\d+)'), 'checkpoint bytes': got('s00_job', r'checkpoint: (\d+)')},
     'lesson 1': {'calls: Python with one print': got('s01_print', r'one print: (\d+) calls'), 'calls: C with one write': got('s01_print', r'one write: (\d+) calls'), 'read calls for 100,000 bytes (unbuffered, buffered, at once)': got('s01_read', r' +([\d,]+) read calls', 1)},
     'lesson 2': {'processes when the worker leaves the loop, or does not': got('s02_two_forks', r'processes: (\d+)', 1)}, 'lesson 3': {'a pipe holds, bytes': got('s03_pipe', r'holds ([\d,]+)')},
     'lesson 4': {'exit codes (TERM, INT, KILL)': got('s04_stop_the_job', r'exit code (\d+)', 1), 'exit codes as number 1 (no handler, --init, handler, under a shell)': got('s04_number_one', r'BOX exit=(\d+)', 1)},
     'lesson 5': {'voluntary, forced': got('s05_switches', r'  (\w+) +voluntary +(\d+)  forced +(\d+)', 1)}, 'lesson 6': {'share in % (expected, got)': got('s06_nice_shares', r'expected +([\d.]+)%.*= +([\d.]+)%', 1)},
     'lesson 7': {'threads, periods, stopped, CPU time in s': got('s07_limit', r'(\d+) threads: periods +(\d+), stopped in +(\d+),.*CPU time ([\d.]+)', 1), 'workers, trainer waited %': got('s07_starving_loader', r'(\d) workers: the trainer waited for data +(\d+)%', 1), 'CPUs seen, chosen by PyTorch, allowed': [got('s07_which_cpus', r'cpu_count\(\) +(\d+)'), got('s07_which_cpus', r'num_threads\(\) +(\d+)'), got('s07_which_cpus', r'= (\d+) CPUs')]},
     'lesson 8': {'pages, page-table reads of 100,000,000 reads': got('s08_tlb', r'(\d+) pages \(([^)]*)\).*\n +page table read (\d+)', 1)},
     'lesson 9': {'faults at each step': got('s09_first_touch', r'faults +([\d,]+)', 1), 'faults for 2,500 mapped pages': got('s09_mapped_file', r'pages: (\d+) faults'), 'worker 0: faults, MB of its own': got('s09_copy_on_write', r'faults +([\d,]+) +of its own +([\d.]+)', 1)},
     'lesson 10': {'exit code': got('s10_killed', r'exit code: (-\d+)'), 'resident, share, own in MB, added up': got('s10_kinds', r'added up +(\d+) +(\d+) +(\d+)'), 'whole container, MB': got('s10_kinds', r'container: (\d+) MB')},
     'lesson 11': {'kept, resident when full, after free, after malloc_trim': got('s11_freed', r'kept +(\d+) blocks.*full, \+(\d+) after free, \+(\d+) after malloc_trim', 1), 'tensors: full, kept, after del, after malloc_trim': got('s11_tensors', r'\+ *(\d+) MB, +([\d,]+) kept.*: \+ *(\d+) MB, after malloc_trim \+ *(\d+)', 1)},
     'lesson 12': {'C without a lock, of 20,000,000': got('s12_race', r'no lock +(\d+)', 1), 'Python 3.14, of 2,000,000 (first three rows with the GIL)': got('s12_lost', r'  (\w+) +of 2,000,000: +([\d,]+) +([\d,]+) +([\d,]+)', 1), 'rough ns: addition, atomic, lock, system call': got('s12_price', r'addition ([\d.]+) ns.*atomic addition ([\d.]+) ns.*unlock ([\d.]+) ns.*getppid\) ([\d.]+) ns', 1)},
     'lesson 13': {'slept (loader, trainer)': got('s13_queue', r'loader (\d+) times, trainer (\d+)'), 'looks in 0.5 s': got('s13_queue', r'([\d,]+) looks')},
     'lesson 14': {'threads, own MB, kernel stacks MB, switches for 1,000 messages': got('s14_connections', r'threads +([\d,]+), own memory \+(\d+) MB, kernel stacks \+(\d+) MB;.*switches ([\d,]+)', 1)},
     'lesson 15': {'bytes from the disk per epoch': got('s15_cold_warm', r'from the disk +([\d,]+) bytes', 1)}, 'lesson 16': {'way, cut after, what the restart finds': got('s16_power_cut', r'(in-place|beside|no-fsync) +cut after: (.*?) +-> (.*)', 1)},
     'lesson 17': {'number, processes seen (outside, inside)': got('s17_by_hand', r'I am process +(\d+); processes +(\d+)', 1)}, 'lesson 18': {'worked, with 0 to 7 walls': [int(x) for x in re.search(r'worked: +([\d ]+)', open(H + '/runs/s18_walls.txt').read())[1].split()]},
     'lesson 19': {'exits to the program': len(got('s19_tiny_vm', r'(?m)^exit (\d)', 1)), 'all exits': got('s19_tiny_vm', r'@exits: (\d+)')}}
    return r


if __name__ == '__main__':
    d = {'about': "Canonical numbers of the operating systems course's world. Written by build_numbers.py; quote from here. One run each unless it says otherwise.", 'by_hand (the small machine)': M.facts(), 'measured': runs(),
         'versions': {'this PC and its containers': 'Linux 6.8.0 (Ubuntu), AMD Ryzen 9 9950X, 32 CPUs', 'guest': 'Linux 6.12.123 (Debian 13), 4 CPUs, 4 GB', 'in both': 'Debian 13, glibc 2.41, Python 3.13.5, PyTorch 2.16.0+cpu, gcc 14.2.0', 's12_lost': 'Python 3.14.3, free-threaded build, on this PC'}}
    s = json.dumps(d, indent=1, ensure_ascii=False); s = re.sub(r'\[\s+([^\[\]{}]*?)\s+\]', lambda m: '[' + re.sub(r'\s*\n\s*', ' ', m[1]) + ']', s)
    open(H + '/numbers.json', 'w').write(s + '\n'); print(len(s), 'bytes')
