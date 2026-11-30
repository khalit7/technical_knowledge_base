"""Recompute every derived number the page quotes from the transcribed tables (tables.json) and write inputs/recompute.json.

  python3 recompute.py      (build.sh runs it; exits 1 if a check that should agree does not)

Each check: id, what, paper (printed value or None for numbers derived here), ours, where, tol, result
('agrees', 'derived' or 'differs'). Rounding is half-up with exact decimals, at the printed precision.
"""
import json, math, os, sys
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
T = {t['key']: t for t in json.load(open(os.path.join(HERE, 'tables.json')))}
TOY = json.load(open(os.path.join(HERE, 'inputs', 'toy_ref.json')))
C = []


def rnd(x, d):
    return float(Decimal(repr(x)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP))


def chk(i, what, paper, ours, where, tol=1e-9, d=None):
    if d is not None and not isinstance(ours, (list, str)): ours = rnd(ours, d)
    if paper is None: res = 'derived'
    elif isinstance(paper, (list, str)): res = 'agrees' if paper == ours else 'differs'
    else: res = 'agrees' if abs(paper - ours) <= tol + 1e-12 else 'differs'
    C.append(dict(id=i, what=what, paper=paper, ours=ours, where=where, result=res))


def row(t, *names):
    for r in T[t]['rows']:
        if all(n in r['cells'] for n in names): return r
    raise KeyError(names)


# ---- Table 4: averages and gains
acc = T['t4']['rows']
for r in acc:
    chk('t4_avg_%s_%s' % (r['scale'][:4].strip(), r['cells'][0]), 'Table 4 mean of 10 tasks, %s %s' % (r['scale'], r['cells'][0]), r['v'][-1], sum(r['v'][1:11]) / 10, 'Table 4', 0.05, 1)
base = {r['scale']: r for r in acc if r['cells'][0] == 'OLMo3'}
gain = {}
for r in acc:
    if r['cells'][0] == 'OLMo3': continue
    g = r['v'][-1] - base[r['scale']]['v'][-1]; gain[(r['scale'], r['cells'][0])] = g
paper_gain = {('700M dense', 'MoLT-R'): 2.6, ('700M dense', 'U-MoLT'): 2.5, ('1.5B dense', 'U-MoLT'): 1.4, ('3B MoE (660M active)', 'U-MoLT'): 2.1}
for k, v in paper_gain.items():
    chk('acc_gain_%s_%s' % (k[0][:4].strip(), k[1]), 'mean accuracy gain over OLMo3 (points), %s %s' % k, v, gain[k], '§1, §4.3', 1e-9, 1)
u7 = row('t4', 'U-MoLT', '72.4'); b7 = base['700M dense']
d7 = [u - b for u, b in zip(u7['v'][1:11], b7['v'][1:11])]
chk('copa_gain_700', 'COPA gain at 700M, U-MoLT (points)', None, d7[8], 'Table 4', d=1)
chk('gain_700_wo_copa', '700M U-MoLT mean gain over the other 9 tasks (points)', None, (sum(d7) - d7[8]) / 9, 'Table 4, derived', d=2)
chk('copa_share_700', 'share of the 700M U-MoLT mean gain that COPA supplies (%)', None, 100 * d7[8] / sum(d7), 'Table 4, derived', d=0)
r3 = row('t4', 'U-MoLT', '73.2'); b3 = base['3B MoE (660M active)']
d3 = [u - b for u, b in zip(r3['v'][1:11], b3['v'][1:11])]
chk('gain_3b_wo_copa', '3B MoE U-MoLT mean gain over the 9 tasks other than COPA (points)', None, (sum(d3) - d3[8]) / 9, 'Table 4, derived', d=2)
chk('tasks_up_3b', '3B MoE: tasks U-MoLT improves (of 10)', 10, sum(x > 0 for x in d3), '§4.3')
r15 = row('t4', 'U-MoLT', '74.8'); b15 = base['1.5B dense']
d15 = [u - b for u, b in zip(r15['v'][1:11], b15['v'][1:11])]
chk('tasks_up_15', '1.5B: tasks improved, tied', [9, 1], [sum(x > 0 for x in d15), sum(abs(x) < 1e-9 for x in d15)], '§4.3')
# ---- Table 5
ppl = T['t5']['rows']
for r, s in zip(ppl, [a['scale'] for a in acc]):
    chk('t5_avg_%s_%s' % (s[:4].strip(), r['cells'][0]), 'Table 5 mean of 10 domains, %s %s' % (s, r['cells'][0]), r['v'][-1], sum(r['v'][1:11]) / 10, 'Table 5', 0.005, 2)
pb = {s: r for r, s in zip(ppl, [a['scale'] for a in acc]) if r['cells'][0] == 'OLMo3'}
chk('ppl_gain_3b', '3B MoE mean perplexity reduction', 0.75, pb['3B MoE (660M active)']['v'][-1] - ppl[6]['v'][-1], 'abstract, §4.3', 1e-9, 2)
allten = all(all(u < b for u, b in zip(r['v'][1:11], pb[s]['v'][1:11])) for r, s in zip(ppl, [a['scale'] for a in acc]) if r['cells'][0] != 'OLMo3')
chk('ppl_all_domains', 'every looped model lower in all 10 domains at every scale', True, allten, '§4.3')
# ---- Table 10 and 11: token efficiency against compute
for r in T['t10']['rows']:
    chk('t10_speed_' + r['cells'][0], 'speedup 400/match, ' + r['cells'][0], r['v'][6], 400 / r['v'][5], 'Table 10', 1e-9, 1)
    chk('t10_dppl_' + r['cells'][0], 'ΔPPL % = 100(exp ΔCE - 1), ' + r['cells'][0], r['v'][4], 100 * (math.exp(r['v'][3]) - 1), 'Table 10 (from rounded ΔCE)', 0.06, 2)
dom = [r for r in T['t10']['rows'] if r['cells'][0] != 'Equal-domain mean']
chk('t10_meanCE_olmo', 'equal-domain mean CE, OLMo3', 2.598, sum(r['v'][1] for r in dom) / 11, 'Table 10', 0.0005, 3)
chk('t10_meanCE_umolt', 'equal-domain mean CE, U-MoLT', 2.553, sum(r['v'][2] for r in dom) / 11, 'Table 10', 0.0005, 3)
chk('match_range', 'range of per-domain speedups', [1.4, 2.1], [rnd(min(400 / r['v'][5] for r in dom), 1), rnd(max(400 / r['v'][5] for r in dom), 1)], '§A.1')
fl = row('t11', 'Theoretical training FLOPs (PFLOPs)')
flop_ratio = 4.918 / 2.446
chk('flop_ratio', 'training FLOPs, U-MoLT over OLMo3', 2.01, flop_ratio, 'Table 11', 1e-9, 2)
chk('gpuh_ratio', 'H20 GPU-hours, U-MoLT over OLMo3', 1.99, 14026 / 7049, 'Table 11', 1e-9, 2)
chk('fewer_tokens', 'fewer tokens to match (%)', 41.8, 100 * (1 - 232.8 / 400), 'Table 11', 1e-9, 1)
chk('flop_equal_tokens', 'tokens at which U-MoLT has spent OLMo3\'s whole training FLOPs (B)', 198.9, 400 / flop_ratio, '§A.1', 1e-9, 1)
chk('compute_to_match', 'U-MoLT training FLOPs to reach OLMo3\'s final mean CE, as a multiple of OLMo3\'s 400B run', None, 232.8 * flop_ratio / 400, 'Tables 10 and 11, derived', d=2)
chk('domains_before_flop_equal', 'domains where U-MoLT matches OLMo3 before spending OLMo3\'s FLOPs (of 11)', None, sum(r['v'][5] < 400 / flop_ratio for r in dom), 'Tables 10 and 11, derived')
chk('eval_blocks', 'eval block executions per token, U-MoLT over OLMo3', 1.5, 57 / 38, 'Table 11', 1e-9, 2)
# ---- Tables 6 and 7: decoding
def red(a, b): return 100 * (1 - a / b)
for m, h1, h2 in (('MoLT-KV', 46.7, 46.5), ('U-MoLT', 31.5, 28.0)):
    f = row('t6', m, 'Fixed 2-loop')['v'][6]
    chk('t6_red_h1_' + m, '%s MoL-Hybrid-1 time saved vs fixed 2-loop (%%)' % m, h1, red(row('t6', m, 'MoL-Hybrid-1')['v'][6], f), '§4.4', 1e-9, 1)
    chk('t6_red_h2_' + m, '%s MoL-Hybrid-2 time saved vs fixed 2-loop (%%)' % m, h2, red(row('t6', m, 'MoL-Hybrid-2')['v'][6], f), '§4.4', 1e-9, 1)
for r in T['t7']['rows']:
    for a in (2, 5):
        chk('t7_sum_%s_%s_%d' % (r['cells'][0], r['cells'][1], a), 'prefill + decode = total, %s %s' % (r['cells'][0], r['cells'][1]), r['v'][a + 2], r['v'][a] + r['v'][a + 1], 'Table 7', 0.00011, 4)
for m, lo, hi in (('MoLT-KV', 49.2, 50.0), ('U-MoLT', 32.1, 32.6)):
    f = row('t7', m, 'Fixed 2-loop')['v'][7]
    v = sorted(red(row('t7', m, s)['v'][7], f) for s in ('MoL-Hybrid-1', 'MoL-Hybrid-2'))
    chk('t7_red_' + m, '%s 4,096-token total saved by MoL-Hybrid vs fixed 2-loop (%%, range)' % m, [lo, hi], [rnd(v[0], 1), rnd(v[1], 1)], '§4.4')
L, LE, LD = 12, 6, 6
chk('blocks_kv', 'MoLT-KV blocks per decoding step, fixed 2-loop then MoL', [24, 12], [2 * L, L], '§4.4, Table 12')
chk('blocks_u', 'U-MoLT blocks per decoding step, fixed 2-loop (decoder omitted) then MoL', [18, 12], [2 * LE + LD, LE + LD], '§4.4, Table 12')
chk('kv_u_fixed', 'U-MoLT persistent KV under fixed 2-loop, over a non-looped L-layer model', 1.5, (2 * LE + LD) / L, 'Eq. (10) region, §B.3')
o = row('t7', 'OLMo3', 'Fixed 1-loop')['v']; u = row('t7', 'U-MoLT', 'MoL-Hybrid-2')['v']
chk('u_h2_vs_olmo', 'U-MoLT MoL-Hybrid-2 vs OLMo3, 4,096-token total (ms)', [996.6, 1000.6], [rnd(u[7] * 1000, 1), rnd(o[7] * 1000, 1)], 'abstract')
chk('mol_seq_4096', 'MoLT-KV sequential MoL prefill of 4,096 tokens (s)', None, row('t7', 'MoLT-KV', 'Mixture-of-Loops')['v'][5], 'Table 7')
dce = [r['v'][4] for r in T['t6']['rows']]
chk('dce_range', 'ΔCE range across schedules (vs fixed 2-loop)', [-0.0005, 0.0014], [min(dce), max(dce)], '§4.4')
# ---- Table 8: Qwen continued pretraining
q = T['t8']['rows']
for r in q:
    chk('t8_avg_' + r['cells'][0], 'mean CE of 11 domains, ' + r['cells'][0], r['v'][-1], sum(r['v'][1:12]) / 11, 'Table 8', 0.0005, 3)
chk('qwen_gain_ct1', 'U-MoLT-CT1 mean CE reduction', None, q[0]['v'][-1] - q[1]['v'][-1], 'Table 8', d=3)
chk('ct1_beats_ct2', 'domains where CT1 is below CT2 (of 11)', 11, sum(a < b for a, b in zip(q[1]['v'][1:12], q[2]['v'][1:12])), '§4.5')
chk('qwen_params', 'added parameters (% of 752.39M)', 0.42, 100 * 3.15 / 752.39, '§4.5', 1e-9, 2)
# ---- Table 2: ablation deltas
ce = {r['id']: r['v'][8] for r in T['t2']['rows']}
for i, (a, b, p) in enumerate(((1, 2, 0.019), (2, 3, 0.006), (2, 5, 0.015), (2, 6, 0.013))):
    chk('t2_d%d_%d' % (a, b), 'CE drop from method (%d) to (%d)' % (a, b), p, ce[a] - ce[b], '§4.2', 1e-9, 3)
sp = [ce[d] - ce[s] for d, s in ((7, 8), (9, 10), (11, 12), (13, 14))]
chk('kv_sparse_gain', 'MoLT-KV: sparse below dense by (range)', [0.011, 0.012], [rnd(min(sp), 3), rnd(max(sp), 3)], '§4.2')
trip = [(15, 16, 17), (18, 19, 20), (21, 22, 23), (24, 25, 26), (27, 28, 29), (30, 31, 32)]
chk('reproj_vs_self', 're-proj. below self by (range over 6 triplets)', [0.014, 0.021], [rnd(min(ce[s] - ce[r] for s, _, r in trip), 3), rnd(max(ce[s] - ce[r] for s, _, r in trip), 3)], '§4.2')
chk('reproj_vs_shared', 're-proj. below shared by (range)', [0.009, 0.018], [rnd(min(ce[h] - ce[r] for _, h, r in trip), 3), rnd(max(ce[h] - ce[r] for _, h, r in trip), 3)], '§4.2')
chk('order_all6', 're-proj. < shared < self in all 6 triplets', True, all(ce[r] < ce[h] < ce[s] for s, h, r in trip), '§4.2')
pairs = [(15, 18), (16, 19), (17, 20), (21, 24), (22, 25), (23, 26), (27, 30), (28, 31), (29, 32)]
chk('dense_sparse_pairs', 'U-MoLT dense vs sparse: dense lower, sparse lower, ties', [2, 4, 3],
    [sum(ce[a] < ce[b] for a, b in pairs), sum(ce[a] > ce[b] for a, b in pairs), sum(ce[a] == ce[b] for a, b in pairs)], '§4.2')
dec = [i for i in range(15, 33) if T['t2']['rows'][i - 1]['cells'][3] != 'X loop']
chk('best_decodable', 'lowest CE among U-MoLT rows that allow MoL decoding (current-loop depth KV)', None, min(ce[i] for i in dec), 'Table 2, derived')
chk('best_overall', 'lowest CE in Table 2 (method 29, cross-loop, no MoL decoding)', 3.273, min(ce.values()), '§4.2')
chk('loop_gain_vs_best', 'best decodable U-MoLT gain over the 2-loop residual baseline (2), CE', None, ce[2] - min(ce[i] for i in dec), 'Table 2, derived', d=3)
w = T['t3']['rows']
chk('t3_loop2', 'loop-2 CE, 1:1 then 1:4', [3.279, 3.272], [w[0]['v'][2], w[2]['v'][2]], '§4.2')
# ---- the toy (molt_toy.py): first loop at which each position equals the MoL answer
chk('toy_first_exact', 'toy U-MoLT, 8 positions: first exact loop per position (three seeds)', [1, 2, 3, 4, 5, 6, 7, 8], TOY[0]['first_exact'] if all(t['first_exact'] == TOY[0]['first_exact'] for t in TOY) else 'seeds differ', 'Proposition 1 (bound t+2)')

n = len(C); ag = sum(c['result'] == 'agrees' for c in C); dv = sum(c['result'] == 'derived' for c in C); df = [c for c in C if c['result'] == 'differs']
out = dict(n=n, agree=ag, derived=dv, differs=len(df), checks=C)
json.dump(out, open(os.path.join(HERE, 'inputs', 'recompute.json'), 'w'), indent=0, ensure_ascii=False)
print('recompute: %d checks, %d agree, %d derived, %d differ' % (n, ag, dv, len(df)))
for c in df: print('  DIFFERS', c['id'], c['paper'], c['ours'])
for c in C:
    if c['result'] == 'derived': print('  derived', c['id'], c['ours'])
sys.exit(1 if df else 0)
