"""The card runs of lesson 17, one part at a time, each under 100 s; results are added to card.json.  on_card.py <part>
puzzle1..3: puzzle.py as printed, and with one or both causes repaired, each in a fresh process with an empty cache folder; first1..3: the first step of a fresh process, whole model and block by block, 4 and 8 blocks, order turned each time;
short1..3: batches of 8, 8, 8, 5, 8 with the seconds of each step; turns1..3: eager, whole, blocks and open in turns at two sizes; second1..3: the puzzle without the alarm, started twice with the same cache folder; causes1..6: all eight versions of the puzzle (alarm, number, compiled or not) in one program, in random turns; counter: a whole number that counts the steps inside the model; again: a second start with the cache folder of the first.
PYTHONPATH: src/world, src/model and running_on_a_gpu/src/lesson11/code of the course, and lesson17/code."""
import json, os, re, subprocess, sys, tempfile, time
H = os.path.dirname(os.path.abspath(__file__)); C = H + '/code'; F = H + '/card.json'; part = sys.argv[1]; end = time.time() + 92; rd = lambda n: open(f'{C}/{n}.py').read()
def scrub(s): return re.sub(r'(?<![\w/:.])(?:/[\w.+@~-]+)+/(?=[\w.+-])', '', s)
def run(args, cache, cwd=C, **env):
    r = subprocess.run([sys.executable, '-B', *args], cwd=cwd, capture_output=True, text=True, timeout=max(5, end - time.time()), env={**os.environ, 'TORCHINDUCTOR_CACHE_DIR': cache, 'OMP_NUM_THREADS': '4', **env})
    if r.returncode: raise SystemExit(scrub(r.stderr)[-1500:])
    return {'out': scrub(r.stdout).rstrip('\n'), 'stderr': [l for l in scrub(r.stderr).split('\n') if l and 'TRITON_DEFAULT_FP_FUSION' not in l and 'warn_once' not in l], 'load': round(os.getloadavg()[0], 1)}
def steady(*a, cache, **env): return json.loads(run([H + '/steady.py', *map(str, a)], cache, **env)['out'].split('JSON ')[1])
def swap(s, a, b): assert a in s, a; return s.replace(a, b)
def versions():             # watched.py and puzzle.py, with the alarm taken out, the number made a tensor, or both
    W, Z = rd('watched'), rd('puzzle'); no_alarm = swap(W, '    if x.isnan().any():                         # an alarm\n        print("a number is broken")\n', '')
    tensor = swap(Z, 'Block.fade = min(1.0, (i + 1) / 100)   # attention fades in, 100 steps', 'Block.fade = torch.tensor(min(1.0, (i + 1) / 100), device=device)')
    checked = lambda z: swap(z, '        ms.append(1000 * (time.perf_counter() - start))\n', '        ms.append(1000 * (time.perf_counter() - start))\n        if i % 100 == 0 and loss.isnan():\n            print("a number is broken")\n')
    return {'both causes': (W, Z), 'alarm taken out': (no_alarm, checked(Z)), 'number as a tensor': (W, tensor), 'both repaired': (swap(rd('repaired'), 'Block.forward = forward\n', 'Block.forward = forward\n'), checked(tensor))}
with tempfile.TemporaryDirectory() as t:
    k = int(part[-1]) if part[-1].isdigit() else 0; turn = lambda x: x[k % len(x):] + x[:k % len(x)]
    if part.startswith('puzzle'):
        R = {}
        for n, (w, z) in turn(list(versions().items())):
            with tempfile.TemporaryDirectory() as d:
                open(d + '/watched.py', 'w').write(w); open(d + '/puzzle.py', 'w').write(z); R[n] = run(['puzzle.py'], tempfile.mkdtemp(dir=t), cwd=d)
    elif part.startswith('first'): R = {f'{v} {L}': steady(8, 256, L, 0, v, cache=tempfile.mkdtemp(dir=t)) for v, L in turn([('whole', 4), ('blocks', 4), ('whole', 8), ('blocks', 8)])}
    elif part.startswith('short'): R = json.loads(run([H + '/short.py'], t)['out'].split('JSON ')[1])
    elif part.startswith('turns'): R = [steady(8, 256, 4, 150, 'eager,whole,blocks,open', cache=t), steady(64, 512, 4, 40, 'eager,whole,blocks,open', cache=t)]
    elif part.startswith('second'):      # the puzzle without the alarm, started twice with one cache folder that is empty at first
        w, z = versions()['alarm taken out']; open(t + '/watched.py', 'w').write(w); open(t + '/puzzle.py', 'w').write(z); os.mkdir(t + '/cache'); R = [run(['puzzle.py'], t + '/cache', cwd=t) for _ in range(2)]
    elif part.startswith('causes'): R = json.loads(run([H + '/causes.py', part[-1], '78'], t)['out'].split('JSON ')[1])
    elif part == 'counter': R = json.loads(run([H + '/counter.py'], t)['out'].split('JSON ')[1])
    elif part == 'again': R = [steady(8, 256, 4, 0, 'whole', cache=t) for _ in range(2)]
D = json.load(open(F)) if os.path.exists(F) else {}
D[part] = R; json.dump(D, open(F, 'w'), indent=1); print('done', part)
