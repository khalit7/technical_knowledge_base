"""The simulator against the course's measured runs on the desk (vLLM 0.35.0, Qwen2.5-7B in bf16, one RTX 5090).

The step model takes the bench's measured rates (1,684 GB/s, 220.7 TFLOP/s); two numbers are fitted on two serving results:
t0 on one user's ms per token (9.713), e_c on the 256 users' tokens a second (4,128). Every other row is a prediction. The engine's
settings are the desk's: 256 requests and 2,048 tokens a step, 3,696 blocks of 64 tokens, prefix cache on (prompts share nothing).
Run: nice python3 desk_check.py    writes out/desk.json (about a minute, one core)."""
import json, os, statistics as st, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sim
from presets import MODELS
C = os.path.join(HERE, '..', '..', '..')
W = json.load(open(os.path.join(C, 'src', 'world', 'numbers.json'))); num = lambda k: W[k]['value']
J = lambda *p: json.load(open(os.path.join(C, *p)))
med = st.median
M = MODELS['q25_bf16']
ENG = {'mode': 'cont', 'kv': 'paged', 'bs': 64, 'nblocks': 3696, 'pc': True, 'chunk': True, 'budget': 2048, 'maxseq': 256, 'preempt': 'recompute', 'swapbw': 25e9, 'admit': 'optimistic'}
HW = {'peak': 220.7e12, 'bw': 1684e9, 'ec': 1.0, 'em': 1.0, 'ovh': 0.0, 'ovs': 0.0}
wl = lambda n, rate, U: {'n': n, 'rate': rate, 'plo': 512, 'phi': 512, 'olo': 256, 'ohi': 256, 'maxtok': 256, 'sys': 0, 'share': 0, 'groups': 1, 'turns': 1, 'gap': 0, 'seed': 7, 'closed': U}


def go(hw, U=0, n=None, rate=0, **kw):
    cfg = dict({'w': wl(n, rate, U), 'hw': hw, 'm': M, 'c': dict(ENG), 'slo': [0.5, 0.03]}, **kw)
    r, e, _ = sim.run(cfg)
    m = sim.metrics(r, e, cfg['slo'])
    return dict(tok=m['tps'], tpot=m['tpot'][0] * 1e3, tpot_mean=m['tpot'][3] * 1e3, ttft=m['ttft'][0] * 1e3, p99=m['ttft'][2] * 1e3)


hw = dict(HW)
hw['ovh'] = round((num('vllm.sweep.c1.tpot_ms.median') - sim.step_time(HW, M, [(512 + 128, 1)]) * 1e3) / 1e3, 6)
lo, hi = 0.3, 1.2
for _ in range(9):
    hw['ec'] = (lo + hi) / 2
    if go(hw, 256, 1024)['tok'] < num('vllm.sweep.c256.out_tok_s'):
        lo = hw['ec']
    else:
        hi = hw['ec']
hw['ec'] = round((lo + hi) / 2, 3)
N = {1: 16, 16: 128, 64: 512, 256: 1024}
rows = []
for U in (1, 16, 64, 256):
    m = {k: num('vllm.sweep.c%d.%s' % (U, q)) for k, q in (('tok', 'out_tok_s'), ('tpot', 'tpot_ms.median'), ('ttft', 'ttft_ms.median'))}
    rows.append(dict(name='one card, %d user%s' % (U, 's' if U > 1 else ''), meas=m, sim=go(hw, U, N[U]), fitted_on={1: ['tpot'], 256: ['tok']}.get(U, [])))


def runs(f, c):
    R = J('distributed_and_disaggregated_serving', 'src', 'runs', f)[c]['repeats']
    g = lambda *k: med([(r['summary'][k[0]] if len(k) == 1 else r['summary'][k[0]][k[1]]) for r in R])
    return dict(tok=g('out_tok_s'), tpot=g('tpot_ms', 'median'), ttft=g('ttft_ms', 'median'))


for U in (64, 256):
    rows.append(dict(name='two copies, %d users' % U, meas=runs('mg_rep2.json', 'c%d' % U), sim=go(hw, U, N[U], reps=2), fitted_on=[]))
for U in (1, 64, 256):  # lesson 11's measured path between the two cards: 13 GB/s
    rows.append(dict(name='one card reads, the other writes, %d user%s' % (U, 's' if U > 1 else ''), meas=runs('mg_pdsweep.json', 'c%d' % U),
                     sim=go(hw, U, N[U], disagg=True, np=1, nd=1, xbw=13e9), fitted_on=[]))
opens = []
for lam in (4, 8, 12, 14):
    R = [r['summary'] for r in J('scheduling_and_latency', 'src', 'runs', 'l5_open_r%d.json' % lam)['repeats']]
    x = go(hw, 0, 3000, lam)
    opens.append(dict(lam=lam, meas=dict(tpot=med(r['tpot_ms']['mean'] for r in R), p50=med(r['ttft_ms']['median'] for r in R), p99=med(r['ttft_ms']['p99'] for r in R)),
                      sim=dict(tpot=x['tpot_mean'], p50=x['ttft'], p99=x['p99'])))
rd = lambda x: float('%.5g' % x) if isinstance(x, float) else {k: rd(v) for k, v in x.items()} if isinstance(x, dict) else [rd(v) for v in x] if isinstance(x, list) else x
json.dump(rd(dict(hw=hw, eng=ENG, rows=rows, open=opens)), open(os.path.join(HERE, 'out', 'desk.json'), 'w'), indent=1)
print(hw)
for r in rows:
    print('%-48s' % r['name'], ' | '.join('%s %.4g: %.4g (%+.0f%%)' % (k, r['meas'][k], r['sim'][k], 100 * (r['sim'][k] / r['meas'][k] - 1)) for k in ('tok', 'tpot', 'ttft')))
for r in opens:
    print(rd(r))
