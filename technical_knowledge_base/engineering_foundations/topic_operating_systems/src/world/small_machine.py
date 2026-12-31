"""The small machine, worked out step by step: every by-hand table of the course.
python3 small_machine.py          prints all tables;   python3 small_machine.py 5   prints lesson 5's.
facts() returns the numbers (build_numbers.py stores them); check_world.py works them out a second way."""
import sys
from fractions import Fraction as Fr
from itertools import combinations, product

PROGRAMS = ('trainer', 'evaluator', 'notebook')
# lesson 5: (ms on the CPU, ms of waiting afterwards), all three start at time 0 in this order
WORK = {'trainer': [(13, 0)], 'evaluator': [(7, 0)], 'notebook': [(1, 5), (1, 5), (1, 0)]}
WEIGHT = {'trainer': 7, 'evaluator': 2, 'notebook': 1}                       # lesson 6
REQUEST = 14                                                                 # ms of CPU asked for at a time, lesson 6


# ---- lesson 5: the queue
def share_cpu(work, slice_ms=None, cpus=1):
    """First come first served (slice_ms None) or slices. A program that wakes goes to the end of the queue;
    if one wakes in the same millisecond in which a slice ends, the woken one goes first. A slice that ends with nobody waiting goes on.
    A run that goes on in this way counts as a new run without a switch (its row has the same program again)."""
    todo = {n: [list(p) for p in w] for n, w in work.items()}; queue, since = list(work), dict.fromkeys(work, 0)
    waited, longest, end, waking, on, runs, t = dict.fromkeys(work, 0), dict.fromkeys(work, 0), {}, [], [None] * cpus, [], 0
    while len(end) < len(work):
        for when, n in sorted(waking):
            if when == t: queue.append(n); since[n] = t
        waking = [w for w in waking if w[0] > t]; back = []
        for c in range(cpus):
            if not on[c]: continue
            n, start = on[c]; part = todo[n][0]
            if part[0] == 0:
                runs.append(dict(cpu=c, who=n, start=start, end=t, why='waits' if len(todo[n]) > 1 else 'done')); on[c] = None; todo[n].pop(0)
                if todo[n]: waking.append((t + part[1], n))
                else: end[n] = t
            elif slice_ms and t - start == slice_ms:
                runs.append(dict(cpu=c, who=n, start=start, end=t, why='slice over' if queue else 'goes on')); on[c] = None if queue else (n, t)
                if queue: back.append(n)
        for n in back: queue.append(n); since[n] = t
        for c in range(cpus):
            if on[c] is None and queue:
                n = queue.pop(0); on[c] = (n, t); w = t - since[n]; waited[n] += w; longest[n] = max(longest[n], w)
            if on[c]: todo[on[c][0]][0][0] -= 1
        t += 1
    runs.sort(key=lambda r: (r['start'], r['cpu'])); switches = 0
    for c in range(cpus): mine = [r['who'] for r in runs if r['cpu'] == c]; switches += sum(a != b for a, b in zip(mine, mine[1:]))
    return dict(runs=runs, end=end, waited=waited, longest_wait=longest, switches=switches, forced=sum(r['why'] == 'slice over' for r in runs), all_done=max(end.values()), idle=cpus * max(end.values()) - sum(r['end'] - r['start'] for r in runs))


# ---- lesson 6: fair shares.  v = CPU time / weight;  V = sum(w v) / sum(w);  owed = w (V - v);  due = v + request / w
def fair(rule, picks=10, join=None):
    """rule 'smallest': the smallest v runs next.  rule 'eevdf': of those with v <= V (owed time), the earliest due.
    join (name, pick): this program is asleep until that pick and is then placed at v = V (nothing owed, nothing to pay back)."""
    v, due, rows, t, ran = {}, {}, [], 0, dict.fromkeys(WEIGHT, 0)
    for n, w in WEIGHT.items():
        if not join or n != join[0]: v[n] = Fr(0); due[n] = Fr(REQUEST, w)
    for k in range(picks):
        V = sum(WEIGHT[n] * v[n] for n in v) / sum(WEIGHT[n] for n in v)
        if join and k == join[1]: v[join[0]] = V; due[join[0]] = V + Fr(REQUEST, WEIGHT[join[0]])
        ok = [n for n in v if v[n] <= V]; n = min(v, key=lambda n: v[n]) if rule == 'smallest' else min(ok, key=lambda n: due[n])
        rows.append(dict(t=t, V=V, v=dict(v), due=dict(due), owed={m: WEIGHT[m] * (V - v[m]) for m in v}, may=ok, runs=n))
        v[n] += Fr(REQUEST, WEIGHT[n]); due[n] = v[n] + Fr(REQUEST, WEIGHT[n]); t += REQUEST; ran[n] += REQUEST
    order = [r['runs'] for r in rows]; first = [i for i, n in enumerate(order) if n == 'trainer']
    return dict(rows=rows, order=order, ran=ran, trainers_longest_wait=max((b - a - 1) * REQUEST for a, b in zip(first, first[1:])))


# ---- lesson 7: a limit of 2 CPUs is 200 ms of CPU time in every 100 ms of clock time
def limited(threads, work_each, quota=200, period=100, start=0):
    """When does a job end whose threads each need work_each ms, all running side by side, if it starts `start` ms into a period with a full budget?"""
    t, left, used, stopped = start, work_each, 0, 0
    while left > 0:
        if t % period == 0 and t > start: used = 0
        if used + threads <= quota: used += threads; left -= 1
        else: stopped += 1
        t += 1
    return dict(took=t - start, stopped=stopped, cpu_time=threads * work_each)


# ---- lessons 8 to 10: eight frames, pages of 100 bytes
FRAMES = 8
TABLES = {'trainer': {0: 5, 1: 6, 2: 4}, 'evaluator': {0: 3, 1: 0}, 'notebook': {0: 1, 1: 7}}
WHAT = {0: 'program text', 1: 'variables', 2: 'numbers', 3: 'more numbers'}       # page 0 has a copy on the disk (the program file), the others have not
LAST_USED = {5: 90, 6: 94, 4: 97, 3: 95, 0: 96, 1: 40, 7: 43}                       # ms


def translate(table, address):
    page, offset = divmod(address, 100); return None if page not in table else table[page] * 100 + offset


def misses(pages, places=2):
    """The TLB as a short list of the last pages looked up."""
    known, miss = [], 0
    for p in pages:
        if p in known: known.remove(p)
        else: miss += 1; known = known[-(places - 1):] if len(known) == places else known
        known.append(p)
    return miss


def memory_story():
    T = {n: dict(t) for n, t in TABLES.items()}; out = {'same address 134': {n: translate(T[n], 134) for n in T}}
    free = [f for f in range(FRAMES) if not any(f in t.values() for t in T.values())]; out['free at first'] = free[:]
    T['trainer'][3] = free.pop(0); used = dict(LAST_USED); used[T['trainer'][3]] = 99
    out['first touch: trainer, address 320'] = dict(frame=T['trainer'][3], place=translate(T['trainer'], 320), free=len(free))
    owner = {f: (n, p) for n, t in T.items() for p, f in t.items()}; order = sorted(used, key=used.get)
    clean = next(f for f in order if owner[f][1] == 0); dirty = next(f for f in order if owner[f][1] != 0); big = max(T, key=lambda n: len(T[n]))
    out['ninth page: evaluator, address 250'] = {'a page with a copy on the disk is dropped': dict(frame=clean, was=owner[clean], place=clean * 100 + 50, written=0),
                                               'no such page, but swap space: written out first': dict(frame=dirty, was=owner[dirty], place=dirty * 100 + 50, written=1),
                                               'neither: the program with the most pages is killed': dict(killed=big, frees=len(T[big]))}
    return out


def fork_story():
    """The trainer (alone now) forks worker 0. Both tables lead to the same frames; a write to a shared frame makes a copy for the writer."""
    trainer = {0: 5, 1: 6, 2: 4, 3: 2}; T = {'trainer': trainer, 'worker 0': dict(trainer)}; rows = []
    used = lambda: sorted({f for t in T.values() for f in t.values()})
    rows.append(dict(what='after the fork', copied=None, tables={n: dict(t) for n, t in T.items()}, frames=len(used())))
    for who, page in (('worker 0', 1), ('trainer', 1), ('trainer', 3), ('worker 0', 3)):
        other = next(n for n in T if n != who); copied = None
        if T[who][page] == T[other][page]: copied = next(f for f in range(FRAMES) if f not in used()); T[who][page] = copied
        rows.append(dict(what=f'{who} writes to address {page * 100 + 34}', copied=copied, tables={n: dict(t) for n, t in T.items()}, frames=len(used())))
    return dict(rows=rows, faults=4, copies=sum(r['copied'] is not None for r in rows), still_shared=[p for p in trainer if T['trainer'][p] == T['worker 0'][p]], a_full_copy_would_need=8)


# ---- lesson 11: a heap of 28 units, sizes in units
HEAP = [('weights', 8), ('batch', 5), ('metrics', 6), ('grads', 4), ('names', 2)]


def heap_story(size=28, unit_page=4):
    at, place = 0, {}
    for n, s in HEAP: place[n] = (at, s); at += s
    def holes(gone):
        out, x = [], 0
        for n, (a, s) in place.items():
            if n in gone: continue
            if a > x: out.append((x, a - x))
            x = a + s
        return out + ([(x, size - x)] if x < size else [])
    h = holes({'batch', 'grads'}); all_but = holes({'weights', 'batch', 'metrics', 'grads'})
    a, s = place['names']; kept = set(range(a // unit_page, (a + s - 1) // unit_page + 1))
    return dict(place=place, holes=h, free=sum(x[1] for x in h), largest=max(x[1] for x in h), wanted=7, fits=any(x[1] >= 7 for x in h),
                first_fit_for_3=next(x for x in h if x[1] >= 3), best_fit_for_3=min((x for x in h if x[1] >= 3), key=lambda x: x[1]),
                after_metrics_too=holes({'batch', 'metrics', 'grads'}), only_names_left=dict(used=s, pages=size // unit_page, pages_still_needed=sorted(kept), empty_pages=size // unit_page - len(kept), pages_free_at_the_end=size // unit_page - 1 - max(kept)))


# ---- lesson 12: every order of two threads' three steps
START, ADD = 20, (8, 5)


def race():
    res = {}
    for first in combinations(range(6), 3):
        x, reg, step = START, [None, None], [0, 0]
        for i in range(6):
            t = 0 if i in first else 1; k = step[t]; step[t] += 1
            if k == 0: reg[t] = x
            elif k == 1: reg[t] += ADD[t]
            else: x = reg[t]
        res[x] = res.get(x, 0) + 1
    return dict(right=START + sum(ADD), orders=sum(res.values()), results=dict(sorted(res.items())))


# ---- lesson 13
def two_locks(order1=('model', 'log'), order2=('log', 'model')):
    """All ways in which two threads can walk: take, take, give back, give back. Counts the walks that end stuck and those that end well."""
    prog = [[('take', order1[0]), ('take', order1[1]), ('give', order1[1]), ('give', order1[0])], [('take', order2[0]), ('take', order2[1]), ('give', order2[1]), ('give', order2[0])]]
    def walk(pos, held):
        moves = [t for t in (0, 1) if pos[t] < 4 and not (prog[t][pos[t]][0] == 'take' and prog[t][pos[t]][1] in held)]
        if not moves: return (1, 0) if pos == (4, 4) else (0, 1)
        good = stuck = 0
        for t in moves:
            what, l = prog[t][pos[t]]; g, s = walk((pos[0] + (t == 0), pos[1] + (t == 1)), held | {l: t} if what == 'take' else {k: v for k, v in held.items() if k != l}); good += g; stuck += s
        return good, stuck
    g, s = walk((0, 0), {}); return dict(end_well=g, stuck=s)


def batch_queue(places=2, make=3, use=7, batches=7):
    """A worker needs 3 ms per batch, the trainer 7 ms; the queue holds two. Who sleeps, and when?"""
    put, got, done, free_at = [], [], [], 0; ready = 0
    for i in range(batches):
        made = ready + make; at = max(made, got[i - places] if i >= places else 0); put.append(at)
        g = max(at, free_at); got.append(g); free_at = g + use; done.append(free_at); ready = at
    return dict(put=put, taken=got, done=done, worker_sleeps=sum(p - (q + make) for p, q in zip(put, [0] + put[:-1])), trainer_sleeps=got[0] + sum(max(0, g - d) for g, d in zip(got[1:], done)), all_done=done[-1])


# ---- lesson 14: five connections, the ms at which each has something to say
SAYS = {'job 1': [4], 'job 2': [], 'job 3': [4, 9], 'job 4': [15], 'job 5': []}


def waiting(every=1, until=16):
    """Asking each connection every ms, one question each, against one question 'which are ready?' that sleeps until there is an answer."""
    ev = sorted(t for v in SAYS.values() for t in v)
    return dict(messages=len(ev), asking_each=until // every * len(SAYS), one_question=len(set(ev)), threads=len(SAYS))


# ---- lessons 15 and 16: a small disk, blocks of 8 bytes
DISK = {'names (inode 2)': {'ckpt': 7}, 'inode 7': dict(size=20, blocks=[4, 9, 5]), 'inode 8 (the new one)': dict(size=20, blocks=[11, 3, 14])}


def epochs(blocks=5, places=5, n=2):
    known, reads = [], []
    for _ in range(n):
        r = 0
        for b in range(blocks):
            if b in known: known.remove(b)
            else: r += 1; known = known[1:] if len(known) == places else known
            known.append(b)
        reads.append(r)
    return reads


IN_PLACE = ['open (cuts the file to 0 bytes)', 'write block 1', 'write block 2', 'write block 3']
BESIDE = ['create ckpt.tmp', 'write block 1', 'write block 2', 'write block 3', 'fsync the file', 'rename ckpt.tmp to ckpt', 'fsync the folder']


def cut(steps):
    """The power goes after step k. Everything not yet forced to the disk may or may not have reached it, in any combination (POSIX promises no more).
    What can the name 'ckpt' lead to afterwards? old, new, or broken (empty or partly written)."""
    rows = []
    for k in range(len(steps) + 1):
        done = steps[:k]; pending, sure = [], set()
        for s in done:
            if s == 'fsync the file': sure |= {p for p in pending if 'block' in p or 'open' in p}; pending = [p for p in pending if p not in sure]
            elif s == 'fsync the folder': sure |= {p for p in pending if 'ckpt.tmp' in p}; pending = [p for p in pending if p not in sure]      # names only: the content of a file needs its own fsync
            else: pending.append(s)
        found = {}
        for pick in product((0, 1), repeat=len(pending)):
            on = sure | {p for p, y in zip(pending, pick) if y}; blocks = sum(f'write block {i}' in on for i in (1, 2, 3)); beside = 'create ckpt.tmp' in steps
            if beside: r = ('new' if blocks == 3 else 'broken') if 'rename ckpt.tmp to ckpt' in on else 'old'
            else: r = 'old' if not on else 'new' if blocks == 3 and len(on) == 4 else 'broken'
            found[r] = found.get(r, 0) + 1
        rows.append(dict(after=steps[k - 1] if k else 'nothing yet', possible=found))
    return rows


def killed(steps):
    """Only the program is killed, the kernel lives: every finished call stays. The file as the next program reads it."""
    if steps is IN_PLACE: return ['old', 'broken: 0 bytes', 'broken: 8 bytes', 'broken: 16 bytes', 'new']
    return ['old'] * 6 + ['new'] * 2


# ---- lessons 17 to 19
LAYERS = [('your change (writable)', {'train.py': 'v2', 'notes.txt': 'removed'}), ('torch', {'torch': 'yes', 'notes.txt': 'about torch'}), ('Debian', {'python3': '3.13', 'train.py': 'v1', 'sh': 'dash'})]
PIDS = {'trainer': (4120, 1), 'worker 0': (4131, 7), 'worker 1': (4132, 8)}      # outside, inside (as in a run: a container's numbers start at 1)
GUEST_FRAMES = {5: 9, 6: 2, 4: 7}                                                # lesson 19: the guest's frames 5, 6, 4 lie in the host's frames 9, 2, 7


def look(name):
    for layer, files in LAYERS:
        if name in files: return None if files[name] == 'removed' else (layer, files[name])


def facts():
    s = lambda x: float(x) if isinstance(x, Fr) else {k: s(v) for k, v in x.items()} if isinstance(x, dict) else [s(v) for v in x] if isinstance(x, (list, tuple)) else x
    f = {'lesson 2': {'loop of two forks, child goes on in the loop': 4, 'loop of two forks, child leaves the loop': 3, 'three forks in a row': 8},
         'lesson 5': {'work': WORK, 'first come first served': share_cpu(WORK), 'slices of 3 ms': share_cpu(WORK, 3), 'two CPUs, slices of 3 ms': share_cpu(WORK, 3, 2)},
         'lesson 6': {'weights': WEIGHT, 'request, ms': REQUEST, 'smallest first': fair('smallest'), 'eevdf': fair('eevdf'), 'eevdf, the notebook wakes at 42 ms': fair('eevdf', 10, ('notebook', 3))},
         'lesson 7': {'limit': '2 CPUs = 200 ms in every 100 ms', '8 threads, 40 ms each': limited(8, 40), '2 threads, 160 ms each': limited(2, 160), '8 threads, 24 ms each': limited(8, 24), '8 threads, 400 ms each': limited(8, 400), '2 threads, 1600 ms each': limited(2, 1600)},
         'lesson 8': {'page bytes': 100, 'tables': TABLES, '134 leads to': {n: translate(t, 134) for n, t in TABLES.items()}, 'tlb misses of 12 reads, page after page': misses([1] * 4 + [2] * 4 + [3] * 4), 'tlb misses of 12 reads, from page to page': misses([1, 2, 3] * 4), 'real page bytes': 4096, 'bits': [9, 9, 9, 9, 12]},
         'lesson 9 and 10': memory_story(), 'lesson 9, fork': fork_story(), 'lesson 11': heap_story(), 'lesson 12': race(),
         'lesson 13': {'opposite order': two_locks(), 'same order': two_locks(order2=('model', 'log')), 'queue': batch_queue()}, 'lesson 14': waiting(),
         'lesson 15': {'disk': DISK, 'dataset of 5 blocks, 5 places': epochs(), 'dataset of 5 blocks, 4 places': epochs(places=4)},
         'lesson 16': {'in place': cut(IN_PLACE), 'beside, with fsync': cut(BESIDE), 'beside, without fsync': cut([x for x in BESIDE if x != 'fsync the file']), 'only the program killed, in place': killed(IN_PLACE), 'only the program killed, beside': killed(BESIDE)},
         'lesson 17': {'numbers outside and inside': PIDS, 'train.py': look('train.py'), 'notes.txt': look('notes.txt'), 'sh': look('sh')},
         'lesson 19': {'trainer, address 134': {'in the guest': translate(TABLES['trainer'], 134), 'in the host': GUEST_FRAMES[TABLES['trainer'][1]] * 100 + 34}, 'table reads for one address, 4 levels': 4, 'inside a guest, 4 levels each': (4 + 1) * (4 + 1) - 1}}
    return s(f)


if __name__ == '__main__':
    want = sys.argv[1:]
    def head(n, t): show = not want or str(n) in want; print(f'\n== lesson {n}: {t} ==') if show else None; return show
    num = lambda x: str(round(float(x), 2)).removesuffix('.0')
    if head(5, 'three programs; ms on the CPU: trainer 13, evaluator 7, notebook 1 + 1 + 1 with 5 ms of waiting between'):
        for name, a in (('first come first served', (None, 1)), ('slices of 3 ms', (3, 1)), ('slices of 3 ms, two CPUs', (3, 2))):
            r = share_cpu(WORK, *a); print(f'-- {name}'); [print(f"  CPU {x['cpu']}  {x['start']:2} to {x['end']:2}  {x['who']:10} {x['why']}") for x in r['runs']]
            for n in WORK: print(f"  {n:10} ends at {r['end'][n]:2}, waited for a CPU {r['waited'][n]:2} ms in all, longest {r['longest_wait'][n]}")
            print(f"  all done at {r['all_done']}, CPU idle {r['idle']} ms, switches {r['switches']}, forced {r['forced']}")
    if head(6, 'fair shares; weights 7, 2, 1; a request is 14 ms, so v grows by 2, 7 or 14'):
        for name, r in (('smallest v first', fair('smallest')), ('EEVDF: owed time, then earliest due', fair('eevdf')), ('EEVDF, the notebook wakes at 42 ms', fair('eevdf', 10, ('notebook', 3)))):
            print(f'-- {name}\n   t     V    v (trainer, evaluator, notebook)   due                owed, ms              runs')
            for x in r['rows']: c = lambda d: ' '.join(f"{num(d[n]) if n in d else '-':>6}" for n in WEIGHT); print(f"  {x['t']:3} {num(x['V']):>5}  {c(x['v'])}   {c(x['due'])}   {c(x['owed'])}   {x['runs']}")
            print('  CPU time:', r['ran'], "; the trainer's longest wait:", r['trainers_longest_wait'], 'ms')
    if head(7, 'a limit of 2 CPUs: 200 ms of CPU time in every 100 ms'):
        for n, w in ((8, 24), (8, 40), (2, 160), (8, 400), (2, 1600)): print(f'  {n} threads, {w} ms each:', limited(n, w))
    if head(8, 'eight frames, pages of 100 bytes'):
        for n, t in TABLES.items(): print(f'  {n:10}', ', '.join(f'page {p} in frame {f}' for p, f in t.items()), f'; address 134 is at {translate(t, 134)}')
        print('  12 reads, page after page:', misses([1] * 4 + [2] * 4 + [3] * 4), 'look-ups;  from page to page:', misses([1, 2, 3] * 4), '(the TLB holds 2 pages)')
    if head('9', 'first touch, the ninth page, a fork') | (want == ['10']):
        for k, v in memory_story().items(): print(' ', k, v)
        for r in fork_story()['rows']: print(f"  {r['what']:36} trainer {list(r['tables']['trainer'].values())}  worker 0 {list(r['tables']['worker 0'].values())}  frames in use {r['frames']}", '' if r['copied'] is None else f"copied to frame {r['copied']}")
    if head(11, 'a heap of 28 units'):
        for k, v in heap_story().items(): print(f'  {k}: {v}')
    if head(12, 'two threads add 8 and 5 to 20'): print(' ', race())
    if head(13, 'two locks; a queue of two'): print('  opposite order', two_locks(), '; same order', two_locks(order2=('model', 'log'))); print('  queue', batch_queue())
    if head(14, 'five connections'): print(' ', waiting())
    if head(15, 'five blocks read twice'): print('  disk reads per epoch: room for 5', epochs(), '; room for 4', epochs(places=4))
    if head(16, 'the power goes after each step: what can the name ckpt lead to?'):
        for name, s in (('in place', IN_PLACE), ('beside and renamed', BESIDE), ('beside, without fsync', [x for x in BESIDE if x != 'fsync the file'])): print(f'-- {name}'); [print(f"  after {r['after']:34} {r['possible']}") for r in cut(s)]
    if head(17, 'layers'): [print(f'  {n}: {look(n)}') for n in ('train.py', 'notes.txt', 'torch', 'sh')]
    if head(19, 'one address through two tables'): print(' ', facts()['lesson 19'])
