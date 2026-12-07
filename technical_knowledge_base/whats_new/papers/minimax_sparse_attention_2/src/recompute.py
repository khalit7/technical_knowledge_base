"""Recompute every derived number the page quotes and write inputs/recompute.json.

  python3 recompute.py      (build.sh runs it; exits 1 if a check that should agree does not)

Inputs: tables.json (the paper's tables and Figure 13's printed labels, mk_tables.py), the configurations below (MSA2 and
M4 from the paper's §2.2 and the M4 report's §4.2, inputs/m4_report_extract.txt; MSA and M3 from M3's config.json as the
MiniMax page of this knowledge base records it). Each check: id, what, paper (printed value, or None for a number derived
here), ours, where, result ('agrees', 'derived' or 'differs'). Rounding is half-up with exact decimals at the printed precision.
"""
import json, math, os, sys, struct
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
T = {t['key']: t for t in json.load(open(os.path.join(HERE, 'tables.json')))}
C = []

# ---- configurations (per attention layer unless said otherwise)
MSA = dict(name='MSA (MiniMax-M3)', Hq=64, Hkv=4, dh=128, dv=128, shared=False, k=16, B=128, HI=4, dI=128, comp=1, layers=60, idx_layers=57)
MSA2 = dict(name='MSA2 (MiniMax-M4)', Hq=128, Hkv=1, dh=256, dv=192, shared=True, k=128, B=16, HI=16, dI=128, comp=4, layers=68, idx_layers=68)
N1M = 1048576


def rnd(x, d):
    return float(Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP))


def chk(i, what, paper, ours, where, tol=1e-9, d=None, note=''):
    """note: why a difference is expected (the printed inputs are rounded, or the paper's wording is loose).
    A difference with a note is reported as 'differs, explained' and does not fail the build; one without it does."""
    if d is not None and isinstance(ours, (int, float)) and not isinstance(ours, bool): ours = rnd(ours, d)
    if paper is None: res = 'derived'
    elif isinstance(paper, (list, str, bool)): res = 'agrees' if paper == ours else 'differs'
    else: res = 'agrees' if abs(paper - ours) <= tol + 1e-12 else 'differs'
    if res == 'differs' and note: res = 'differs, explained'
    C.append(dict(id=i, what=what, paper=paper, ours=ours, where=where, result=res, note=note))


def cache(c):  # numbers cached per token per layer: main branch, index branch
    main = (1 if c['shared'] else 2) * c['Hkv'] * c['dh']
    return main, c['dI'] / c['comp']


def flops_fwd(c):  # eq. 19: two FLOPs per multiply-add, QK^T and PV over the kB selected tokens
    return 2 * c['Hq'] * c['k'] * c['B'] * (c['dh'] + c['dv'])


def flops_bwd(c):  # recompute QK^T, then dV, dP, dQ, dK: 2 Hq kB (3 dh + 2 dv)
    return 2 * c['Hq'] * c['k'] * c['B'] * (3 * c['dh'] + 2 * c['dv'])


def ai(c, bytes_per=2):  # eq. 21: F/IO when selected KV reads dominate
    G = c['Hq'] / c['Hkv']; skv = ((c['dh'] if c['shared'] else c['dh'] + c['dv'])) * bytes_per
    return 2 * G * (c['dh'] + c['dv']) / skv


m1, i1 = cache(MSA); m2, i2 = cache(MSA2)
chk('budget_msa2', 'MSA2 token budget per query, k × B', 2048, MSA2['k'] * MSA2['B'], '§2.2')
chk('budget_msa', 'MSA token budget per query and GQA group, k × B', 2048, MSA['k'] * MSA['B'], 'MSA paper; M3 config')
chk('main_msa', 'MSA main-branch cache per token and layer (numbers: K and V, 4 KV heads × 128)', None, m1, 'M3 config')
chk('main_msa2', 'MSA2 main-branch cache per token and layer (numbers: one shared 256-wide vector)', None, m2, '§2.2')
chk('main_ratio', 'main-branch cache, MSA over MSA2 ("one quarter of MSA")', 4, m1 / m2, '§3.1.2')
chk('idx_msa2', 'MSA2 index-key cache per token and layer (numbers: one 128-wide key per 4 tokens)', None, i2, '§2.2, §3.4.2', d=0)
chk('total_ratio', 'whole cache per token and layer, main plus index, MSA over MSA2 (abstract: 4x)', 4, (m1 + i1) / (m2 + i2), 'abstract')
mod3 = MSA['layers'] * m1 + MSA['idx_layers'] * i1; mod4 = MSA2['layers'] * (m2 + i2)
chk('model_m3', 'M3: cached numbers per token over all layers (60 × 1,024 + 57 × 128)', None, mod3, 'M3 config', d=0)
chk('model_m4', 'M4: cached numbers per token over all layers (68 × 288)', None, mod4, 'M4 report §4.2', d=0)
chk('model_ratio', 'whole-model cache per token, M3 over M4 (numbers)', None, mod3 / mod4, 'derived', d=2)
chk('m4_main_bytes', 'M4 main cache per token in FP8 over 68 layers (KiB)', None, MSA2['layers'] * m2 / 1024, 'derived', d=1)
chk('m3_main_bytes', 'M3 main cache per token in BF16 over 60 layers (KiB)', 120, MSA['layers'] * m1 * 2 / 1024, 'MiniMax page', d=1)
chk('m4_main_1m', 'M4 main cache for one 1,048,576-token sequence, FP8 (GiB)', None, MSA2['layers'] * m2 * N1M / 2 ** 30, 'derived', d=1)
chk('m3_main_1m', 'M3 main cache for one 1,048,576-token sequence, BF16 (GiB)', None, MSA['layers'] * m1 * 2 * N1M / 2 ** 30, 'derived', d=1)
chk('page_bytes', 'one 16-token block of FP8 shared KV (bytes; "exactly 4 KB")', 4096, MSA2['B'] * m2 * 1, '§3.3.1')
chk('cands_1m', 'Top-k candidates at a 1M context (blocks of 16)', 65536, N1M // MSA2['B'], '§4.1')
chk('ids_16bit', 'block ids 0 to 65,535 fit in 16 bits', True, N1M // MSA2['B'] - 1 < 2 ** 16, '§4.1')
chk('G_ratio', 'query heads per KV head, MSA2 over MSA ("expanding G by 8x")', 8, (MSA2['Hq'] / MSA2['Hkv']) / (MSA['Hq'] / MSA['Hkv']), '§3.1.2')
chk('ai_msa', 'eq. 21 arithmetic intensity, MSA, BF16 (FLOPs per byte of selected KV)', None, ai(MSA), 'derived', d=0)
chk('ai_msa2', 'eq. 21 arithmetic intensity, MSA2, BF16', None, ai(MSA2), 'derived', d=0)
chk('ai_msa2_fp8', 'eq. 21 arithmetic intensity, MSA2, FP8', None, ai(MSA2, 1), 'derived', d=0)
chk('ai_ratio', 'arithmetic intensity, MSA2 over MSA at equal precision (8x from G, 2x from sharing, 0.875x from the narrower value)', None, ai(MSA2) / ai(MSA), 'derived', d=1)
chk('fexp_msa', 'eq. 22 matmul FLOPs per exponential, MSA, 2(dh + dv)', None, 2 * (MSA['dh'] + MSA['dv']), 'derived')
chk('fexp_msa2', 'eq. 22 matmul FLOPs per exponential, MSA2', None, 2 * (MSA2['dh'] + MSA2['dv']), 'derived')
chk('fexp_ratio', 'FLOPs per exponential, MSA2 over MSA (the text says doubling dh doubles it; the 192-wide value makes it 1.75x)', None, (MSA2['dh'] + MSA2['dv']) / (MSA['dh'] + MSA['dv']), 'derived', d=2)
f1, f2 = flops_fwd(MSA), flops_fwd(MSA2); b1, b2 = flops_bwd(MSA), flops_bwd(MSA2)
chk('fwd_msa', 'main-branch forward FLOPs per query token and layer, MSA', None, f1, 'eq. 19')
chk('fwd_msa2', 'main-branch forward FLOPs per query token and layer, MSA2', None, f2, 'eq. 19')
chk('fwd_ratio', 'forward FLOPs per token, MSA2 over MSA', None, f2 / f1, 'derived', d=2)
chk('bwd_ratio', 'backward FLOPs per token (with recomputation), MSA2 over MSA', None, b2 / b1, 'derived', d=2)
F = {w['cells'][0]: w['v'] for w in T['f13']['rows']}
fw = F['BF16 training, forward'][5]; bw = F['BF16 training, backward'][5]; pf = F['FP8 inference, prefill'][5]; dc = F['FP8 inference, decode'][5]
chk('f13_pre', 'FP8 prefill TFLOP/s, MSA2 over MSA (abstract)', 4.48, pf, 'Figure 13')
chk('f13_dec', 'FP8 decode TFLOP/s, MSA2 over MSA (abstract)', 8.00, dc, 'Figure 13')
chk('f13_fwd', 'BF16 forward TFLOP/s, MSA2 over MSA', 3.98, fw, '§4.2.4')
chk('f13_bwd', 'BF16 backward TFLOP/s, MSA2 over MSA', 1.54, bw, '§4.2.4')
for k, r, ratio in (('fwd', fw, f2 / f1), ('bwd', bw, b2 / b1), ('pre', pf, f2 / f1), ('dec', dc, f2 / f1)):
    chk('speed_' + k, 'implied main-branch kernel speed per token, MSA2 over MSA, %s (TFLOP/s ratio ÷ FLOPs ratio; same GPU assumed)' % k, None, r / ratio, 'derived', d=2)
    chk('time_' + k, 'implied main-branch time per token and layer, MSA2 over MSA, %s (FLOPs ratio ÷ TFLOP/s ratio)' % k, None, ratio / r, 'derived', d=2)
chk('best_all4', 'MSA2 has the highest relative TFLOP/s in all four workloads', True, all(max(w['v'][1:]) == w['v'][5] for w in T['f13']['rows']), '§4.2.4')
chk('v4_dec', 'V4-Pro CSA decode TFLOP/s relative to MSA', None, F['FP8 inference, decode'][3], 'Figure 13')
# index branch per token at 1M: numbers read and multiply-adds
chk('idx_read_msa', 'MSA index keys read per token and layer at 1M (millions of numbers)', None, i1 * N1M / 1e6, 'derived', d=1)
chk('idx_read_msa2', 'MSA2 index keys read per token and layer at 1M (millions of numbers)', None, i2 * N1M / 1e6, 'derived', d=1)
chk('idx_mac_ratio', 'index multiply-adds per token, MSA2 over MSA (16 heads on a quarter of the keys against 4 heads on all)', None, (MSA2['HI'] * i2) / (MSA['HI'] * i1), 'derived', d=2)
chk('main_read_msa', 'MSA main-branch numbers read per token and layer (4 groups × 2,048 tokens × 256, at most)', None, MSA['Hkv'] * 2048 * 2 * MSA['dh'], 'derived')
chk('main_read_msa2', 'MSA2 main-branch numbers read per token and layer (2,048 tokens × 256)', None, 2048 * m2, 'derived')
chk('atomic_frac', 'eq. 26: shared KV cuts the backward dK, dV atomic traffic to dh/(dh + dv) of separate KV', None, MSA2['dh'] / (MSA2['dh'] + MSA2['dv']), 'eq. 26', d=3)
chk('topk_cand_cut', 'blocks of 16 against token-level selection: Top-k candidates', 16, MSA2['B'], '§3.3.1')
# ---- Table 6: the indexer's share of prefill, and its linear growth
r6 = T['t6']['rows']
for r in r6:
    chk('t6_share_' + r['cells'][0], 'Table 6 indexer share at %s (%%)' % r['cells'][0], r['v'][3], 100 * r['v'][1] / r['v'][2], 'Table 6', 0.05, 1)
rest = sorted({rnd(r['v'][2] - r['v'][1], 1) for r in r6})
chk('t6_rest', 'Table 6: total minus indexer time, every column (ms)', None, rest, 'derived')
xs = [int(r['cells'][0][:-1]) for r in r6]; ys = [r['v'][1] for r in r6]
n = len(xs); mx = sum(xs) / n; my = sum(ys) / n
sl = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
chk('t6_slope', 'Table 6 indexer time, least-squares slope (ms per 1K tokens of history)', None, sl, 'derived', d=3)
chk('t6_icpt', 'Table 6 indexer time, intercept (ms)', None, my - sl * mx, 'derived', d=1)
chk('t6_maxres', 'Table 6 indexer time, largest residual from the line (ms)', None, max(abs(y - (my - sl * mx) - sl * x) for x, y in zip(xs, ys)), 'derived', d=2)
idx1008 = [r for r in r6 if r['cells'][0] == '1008K'][0]
rest1008 = idx1008['v'][2] - idx1008['v'][1]
chk('t6_comp_idx', 'indexer time at a 1,008K history after 4x key compression, if its compute falls 4x (ms)', None, idx1008['v'][1] / 4, 'projected from Table 6', d=1)
chk('t6_comp_share', 'indexer share of that prefill step after 4x compression (%)', None, 100 * (idx1008['v'][1] / 4) / (rest1008 + idx1008['v'][1] / 4), 'projected from Table 6', d=1)
# ---- Table 3
a3 = [r for r in T['t3']['rows'] if r['cells'][0] == 'All'][0]
chk('t3_recall_drop', 'Table 3 overall recall lost by dropping the per-head LSE (points)', None, a3['v'][1] - a3['v'][2], 'derived', d=2)
# ---- Table 11
t11 = T['t11']['rows']
for r in t11:
    a, b = r['cells'][2].split(' / ')
    chk('t11_' + r['cells'][0][:3], 'Table 11 %s: %s (%%)' % (r['cells'][0], r['cells'][2]), r['v'][3], 100 * int(a) / int(b), 'Table 11', 0.005, 2)
acc = [100 * int(r['cells'][2].split(' / ')[0]) / 800 for r in t11]
chk('t11_recovered', 'Table 11: share of the compression loss recovered by five uncompressed layers (%)', None, 100 * (acc[1] - acc[0]) / (acc[2] - acc[0]), 'derived', d=1)
# ---- Table 12 macro averages and the "over 80%" claim
for r in T['t12']['rows']:
    chk('t12_macro_%s_%s' % (r['cells'][0], r['cells'][1]), 'Table 12 macro average, %s %s' % (r['cells'][0], r['cells'][1]), r['v'][9], sum(r['v'][2:9]) / 7, 'Table 12', 0.05, 1)
R12 = {(r['cells'][0], r['cells'][1]): r['v'] for r in T['t12']['rows']}
u, ap, km = R12[('1×', 'Uncompressed')], R12[('4×', 'AvgPool')], R12[('4×', 'K-means')]
mk_rec = (km[2] - ap[2]) / (u[2] - ap[2]); mac_rec = (km[9] - ap[9]) / (u[9] - ap[9])
chk('t12_rec_mk', 'Table 12, 4x: share of AvgPool\'s MK loss K-means recovers (%)', None, 100 * mk_rec, 'derived', d=1)
chk('t12_rec_macro', 'Table 12, 4x: share of AvgPool\'s macro loss K-means recovers (%)', None, 100 * mac_rec, 'derived', d=1)
chk('t12_over80', 'K-means recovers over 80% of both losses at 4x', True, mk_rec > .8 and mac_rec > .8, 'Appendix G')
# ---- Table 13 and Table 7
t13 = T['t13']['rows']
chk('t13_drop', 'Table 13: largest drop of either compression below the uncompressed indexer (points; the paper says "within 1.35")', 1.35, max(y - x for r in t13[1:] for x, y in zip(r['v'][1:], t13[0]['v'][1:])), 'Appendix G', 1e-9, 2)
chk('t13_within', 'Table 13: largest change either way (points)', 1.35, max(abs(x - y) for r in t13[1:] for x, y in zip(r['v'][1:], t13[0]['v'][1:])), 'Appendix G', 1e-9, 2,
    note='the largest change is Softmax Pool gaining 1.40 points on QA1; every drop is within the paper\'s 1.35')
chk('t7_eq_t13', 'Table 7 repeats Table 13\'s baseline and Softmax Pool rows', True, T['t7']['rows'][0]['cells'][1:] == t13[0]['cells'][1:] and T['t7']['rows'][1]['cells'][1:] == t13[2]['cells'][1:], 'Tables 7, 13')
# ---- the noise in small-model RULER subsets: the largest swings between variants the paper calls matching
sw = []
for k in ('t2', 't4', 't9'):
    for r in T[k]['rows']:
        if r['grp'] == 'Long-context retrieval': sw.append((abs(r['v'][2] - r['v'][1]), k, r['cells'][0]))
sw.sort(reverse=True)
chk('ruler_swing', 'largest RULER-32K swing between two variants the paper calls matching (points, table, task)', None, [rnd(sw[0][0], 1), sw[0][1], sw[0][2]], 'Tables 2, 4, 9')
t2d = [r['v'][2] - r['v'][1] for r in T['t2']['rows'] if not r['grp'].startswith('Long-context perplexity')]
chk('t2_lower', 'Table 2: tasks (of 8) where the rotary-free value scores lower', None, sum(x < -1e-9 for x in t2d), 'derived')
chk('t2_mk', 'Table 2: RULER-32K MK, rotary-free minus VO-RoPE (points)', None, T['t2']['rows'][4]['v'][2] - T['t2']['rows'][4]['v'][1], 'derived', d=1)
R1 = T['t1']['rows']
gen = [r for r in R1 if r['grp'] == 'General']; ret = [r for r in R1 if r['grp'] == 'Long-context retrieval']
chk('t1_128_general_down', 'Table 1, dh 128: sharing lowers all four general benchmarks', True, all(r['v'][2] < r['v'][1] for r in gen), '§3.1.4')
chk('t1_256_all_up', 'Table 1, dh 256: sharing raises all eight general and retrieval scores', True, all(r['v'][4] > r['v'][3] for r in gen + ret), '§3.1.4')
chk('t1_128_mk', 'Table 1, dh 128: sharing changes RULER-32K MK by (points)', None, ret[0]['v'][2] - ret[0]['v'][1], 'derived', d=1)
chk('t1_128_qa1', 'Table 1, dh 128: sharing changes RULER-32K QA1 by (points)', None, ret[1]['v'][2] - ret[1]['v'][1], 'derived', d=1)
R8 = [r for r in T['t8']['rows'] if not r['grp'].startswith('Long-context perplexity')]
chk('t8_trails', 'Table 8: Layer Share, with or without 1-SWA, below both separate and shared KV on all 8 tasks', True, all(max(r['v'][3], r['v'][4]) < min(r['v'][1], r['v'][2]) for r in R8), 'Appendix B.3')
# ---- Figures 17 and 18 (numbers printed in the text)
chk('f17_extra', 'Top-k union saves beyond mask clipping (points of full volume)', 10.9, 79.6 - 68.7, '§4.3.3', 1e-9, 1)
chk('f18_coal', 'node-level coalescing: 135.8K to 31.0K KV tokens per rank and layer (%)', 77.2, 100 * (1 - 31.0 / 135.8), '§4.3.3', 0.05, 1)
chk('f18_2st', '2-stage exchange: per-NIC maximum 266.9K to 51.4K (%; printed 80.8, within the rounding of its inputs)', 80.8, 100 * (1 - 51.4 / 266.9), '§4.3.3', 0.1, 1)
chk('f18_3st', '3-stage over 2-stage: 51.4K to 39.2K (%)', 23.7, 100 * (1 - 39.2 / 51.4), '§4.3.3', 0.05, 1)
chk('f18_dir', '3-stage over direct: 266.9K to 39.2K (%)', 85.3, 100 * (1 - 39.2 / 266.9), '§4.3.3', 0.05, 1)
# ---- Appendix B
chk('b1_cos', 'B.1: cos(q, o) at init, dh 128, n 8,192: (1 + e dh / n)^(-1/2)', 0.979, (1 + math.e * 128 / 8192) ** -.5, 'Appendix B.1', 1e-9, 3)
chk('b2_kappa', 'B.2: rounding constant κ = (8 ln 2)^(-1/2)', 0.425, (8 * math.log(2)) ** -.5, 'Appendix B.2', 1e-9, 3)
chk('b2_pct', 'B.2: BF16 round-trip error relative to a, per unit ρ, at |sin 2θ| = 1 (%)', 0.12, 100 * (8 * math.log(2)) ** -.5 * 2 ** -8 / math.sqrt(2), 'Appendix B.2', 0.005, 2)


def bf16(x):  # round to nearest even at 8 significand bits
    b = struct.unpack('>I', struct.pack('>f', x))[0]
    b = (b + 0x7FFF + ((b >> 16) & 1)) & 0xFFFF0000
    return struct.unpack('>f', struct.pack('>I', b))[0]


a, bb, th = 0.00197, 1544, 2.524
x1 = a * math.cos(th) - bb * math.sin(th); x2 = a * math.sin(th) + bb * math.cos(th)
chk('b2_x1', 'B.2 example: rotated coordinate a cos θ − b sin θ', -894.011, x1, 'Appendix B.2', 1e-9, 3,
    note='θ is printed to four decimals, which fixes this coordinate only to about ±0.5; the example is reproduced to that precision')
chk('b2_x1_bf16', 'B.2 example: that coordinate stored in BF16', -896, bf16(x1), 'Appendix B.2')
back = math.cos(th) * bf16(x1) + math.sin(th) * bf16(x2)
chk('b2_back', 'B.2 example: a after the BF16 round trip (true value 0.00197)', 3.27, back, 'Appendix B.2', 0.005, 2,
    note='follows the rounding of θ above; either value is about 1,600 times a, which is the point of the example')
chk('b2_blowup', 'B.2 example: the round trip returns at least 1,000 times a', True, abs(back) > 1000 * a, 'Appendix B.2')
chk('b2_half', 'B.2: error removed by fixing one of the two BF16 stores, 1 − 1/√2 (%; "about 30%")', 30, 100 * (1 - 2 ** -.5), 'Appendix B.2', 1, 0)

out = dict(n=len(C), agree=sum(c['result'] == 'agrees' for c in C), derived=sum(c['result'] == 'derived' for c in C),
           explained=sum(c['result'] == 'differs, explained' for c in C), differs=sum(c['result'] == 'differs' for c in C), checks=C)
json.dump(out, open(os.path.join(HERE, 'inputs', 'recompute.json'), 'w'), indent=1, ensure_ascii=False)
for c in C:
    if c['result'] != 'agrees' or '-v' in sys.argv: print(c['result'], c['id'], c['ours'], c['paper'])
print('recompute: %d checks, %d agree, %d derived, %d differ with a reason, %d differ' % (out['n'], out['agree'], out['derived'], out['explained'], out['differs']))
sys.exit(1 if out['differs'] else 0)
