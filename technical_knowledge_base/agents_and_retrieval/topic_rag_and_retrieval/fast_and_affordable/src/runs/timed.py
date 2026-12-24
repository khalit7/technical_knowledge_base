"""Parts A, B and C of PLAN.md: one request at a time. Needs wren's server (gpu.sh). Usage: timed.py calm 1 | calm 2 | work | same | other | small | base
Every answer with its times: ~/kb_data/rag/l20/<part>.json; count.py counts."""
import subprocess
from concurrent.futures import ThreadPoolExecutor
from common import *
def busy(): return {'load': [round(x, 2) for x in os.getloadavg()], 'cards': subprocess.run('nvidia-smi --query-gpu=index,utilization.gpu,memory.used --format=csv,noheader', shell=True, capture_output=True, text=True).stdout.strip().splitlines(), 'clock': time.strftime('%F %T')}
warm = [q for q in OTHER[-12:]]; what = sys.argv[1]
def calm(n):
    S, R = Search(), Rerank(); out = {}; b = busy()
    for i, q in enumerate(warm + s.test):
        c = s.claims[q]; t0 = time.perf_counter(); l, x = S(c); t = time.perf_counter(); l = R([(c, l[:10])])[0]; R.torch.cuda.synchronize(); x['rerank'] = time.perf_counter() - t
        t = time.perf_counter(); p = prompt(q, l[:3]); x['build the prompt'] = time.perf_counter() - t; before = time.perf_counter() - t0; r = ask(p, salt=f'calm{n}-{q}')
        if q in s.test: out[q] = {'three': l[:3], 'stages': x, 'before wren': before, **r}
    T3 = json.load(open(f'{BIG}/prompts.json'))['prompts']; d = sum(out[q]['three'] != T3[q]['three'] for q in s.test); print('first three that differ from lesson 8:', d); keep(f'calm{n}', {'before': b, 'after': busy(), 'rows': out})
def rows(kind, name, model='wren', salt=True, **k):
    J = json.load(open(f'{BIG}/prompts.json'))['prompts']; b = busy()
    for q in s.test[:8]: ask(J[q][kind], model, salt=f'warm-{name}-{q}', **k)
    if not salt: ask('Say yes.', model)
    out = {q: ask(J[q][kind], model, salt=f'{name}-{q}' if salt else 'run-' + name, **k) for q in s.test}; keep(name, {'before': b, 'after': busy(), 'rows': out}); print(name, 'right', sum(right(q, r['answer']) for q, r in out.items()), 'first', round(np.median([r['first'] for r in out.values()]), 3), 'last', round(np.median([r['last'] for r in out.values()]), 3), 'reused', np.median([r['reused'] for r in out.values()]), flush=True)
def other():
    """The training claims for the cascade's limit: lists made the same way, both models, many at once (no times)."""
    S, R = Search(), Rerank(); three = {}
    for q in OTHER: three[q] = R([(s.claims[q], S(s.claims[q])[0][:10])])[0][:3]      # one claim at a time, as in part A
    del R.r; R.torch.cuda.empty_cache()
    with ThreadPoolExecutor(32) as e:
        for m in ('wren', 'small'): keep(f'other-{m}', dict(zip(OTHER, e.map(lambda q: {'three': three[q], **ask(prompt(q, three[q]), m, logprobs=True)}, OTHER))))
if what == 'calm': calm(int(sys.argv[2]))
if what == 'work':
    for k in ('one passage', 'cut passages', 'short answer'): rows(k, k)
if what == 'base': rows('as it was', 'as it was')     # the same prompts as parts B1 to B4 (lesson 8's kept lists), so that those are compared on equal passages
if what == 'small': rows('as it was', 'small', 'small', logprobs=True)
if what == 'same':
    rows('claim first', 'claim first', salt=False); rows('fixed first', 'fixed first', salt=False); rows('fixed first', 'fixed first, nothing stored')
if what == 'other': other()
