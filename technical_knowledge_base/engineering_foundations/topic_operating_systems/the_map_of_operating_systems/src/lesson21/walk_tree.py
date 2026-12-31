"""Walks the decision tree of Practice (practice.py TREE) with every case: the 27 short ones, the five jobs of the Reading tab and the six broken jobs.
Each path must exist, end at an end, and the end must name the expected lesson or case. For the short cases the expected lesson is the one that the card itself names.
usage: python3 walk_tree.py          prints case, path, end, expected lesson, and the number of wrong ones"""
import re, sys
sys.dont_write_bytecode = True
from practice import TREE, DRILL
G, S, H, B, L = [t[0] for t in TREE]; K, M = '"Killed" or 137, no traceback', '1, with a message'; W, D = 'A DataLoader worker', 'State D, the CPUs mostly idle'
drill = [(G, M, 'Shared memory, "No space left on device"'), (B, 'The private part of each worker, and it levels off'), (G, K, 'No, it was at work', 'oom and oom_kill above 0'), (G, M, W), (G, 'Only one process of the job has vanished'), (G, M, 'MemoryError, "Unable to allocate"'), (G, M, 'CUDA out of memory'), (S, D), (S, 'State R', 'Yes'), (S, 'State R', 'Yes'), (S, 'State R', 'Neither'), (G, M, 'Resource temporarily unavailable, "can\'t start new thread"'), (L, 'Processes in state Z'), (L, 'Workers without a trainer'), (G, K, 'Yes'), (G, '143'), (G, '0, after a stop'), (G, K, 'Yes'), (G, M, W), (H, 'A new worker, asleep in a futex wait'), (G, M, 'Too many open files'), (G, M, 'Too many open files'), (G, M, 'An odd error while saving, or a checkpoint that does not load'), (L, 'A file that is empty or broken after a kill or a power cut'), (S, 'Only the first epoch is slow'), (S, D), (S, 'State R', 'Neither')]
cases = [(f'short {i + 1}', p, re.search(r'\[\[(\d+)\]\]|(#pr-\w+)', d[5])) for i, (p, d) in enumerate(zip(drill, DRILL))]; cases = [(n, p, '[[' + m[1] + ']]' if m[1] else m[2]) for n, p, m in cases]
cases += [('job slow', (S, 'State R', 'Yes'), '[[7]]'), ('job killed', (G, K, 'No, it was at work', 'oom and oom_kill above 0'), '[[9]]'), ('job stuck', (H, 'A new worker, asleep in a futex wait'), '[[13]]'), ('job lost, the night', (G, K, 'No, it was at work', 'both 0'), '[[16]]'), ('job lost, the new start', (G, M, 'An odd error while saving, or a checkpoint that does not load'), '[[16]]'), ('job in the container', (G, M, 'Shared memory, "No space left on device"'), '[[3]]')]
cases += [('case 1', drill[5], '#pr-memerr'), ('case 2', drill[6], '#pr-cuda'), ('case 3', (S, 'State R', 'Yes'), '#pr-throttle'), ('case 4', (S, 'State R', 'Yes'), '#pr-threads'), ('case 5', (S, 'State R', 'Neither'), '#pr-starve'), ('case 5 with workers', (S, 'The trainer sleeps, the workers are in state R'), '#pr-starve'), ('case 6', drill[11], '#pr-pids'), ('case 6 with 5 workers, "can\'t start new thread"', drill[11], '#pr-pids')]
assert len(drill) == len(DRILL) == 27; bad = 0; reached = set()
for name, path, want in cases:
    level, end = TREE, None
    for x in path:
        n = next((n for n in level if n[0] == x), None)
        if not n: break
        level, end = (n[2], None) if len(n) == 3 else ([], n[1])
    ok = bool(end) and want in end; bad += not ok; reached.add(path); print('ok   ' if ok else 'WRONG', name, '|', ' > '.join(path), '|', want)
print(len(cases), 'walks,', bad, 'wrong'); sys.exit(bool(bad))
