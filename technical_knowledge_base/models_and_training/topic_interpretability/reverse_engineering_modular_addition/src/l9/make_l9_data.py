"""make_l9_data.py: writes parts/22_js_it9_data.js (the figures' data, window.IT9D) and out/prose.json (every @@key@@
number in the page's text) from the recorded runs: out/key_sets.json, out/curves_<run>.json, out/final.json,
out/circle.json (this folder) and the world's training logs src/world/out/modadd_<run>.json. Run by build.sh.
Plain Python (no torch). Numbers are rounded with Decimal half-up so the page is the same on every machine."""
import json, math, os
from decimal import Decimal, ROUND_HALF_UP
from phases import phases, curves
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'out')
WORLD = os.path.join(HERE, '..', '..', '..', 'src', 'world', 'out')
J = lambda f: json.load(open(os.path.join(OUT, f)))
def r(x, n=2):
    q = Decimal(1).scaleb(-n); return float(Decimal(repr(x)).quantize(q, rounding=ROUND_HALF_UP))
def fs(x, n=2): return f'{r(x, n):.{n}f}'
def sci(x):  # 6.0e-08 -> "6.0 x 10^-8" in HTML
    m, e = f'{x:.1e}'.split('e'); return f'{m} &times; 10<sup>{int(e)}</sup>'
def comma(n): return f'{int(round(n)):,}'
def rng(vals, f=lambda v: fs(v)):
    lo, hi = min(vals), max(vals); return f(lo) if f(lo) == f(hi) else f'{f(lo)} to {f(hi)}'
SEEDS = [f'seed{s}' for s in range(5)]; VARS = ['seed0_wd0', 'seed0_frac50']
KS, FI, CI = J('key_sets.json'), J('final.json'), J('circle.json')
WL = {run: json.load(open(os.path.join(WORLD, f'modadd_{run}.json'))) for run in SEEDS + VARS}
PH = {s: phases(s) for s in SEEDS}
P = {}
# section 1: grokking (world logs, every 10 steps)
sm = {run: WL[run]['summary'] for run in WL}
P['train1'] = rng([sm[s]['train_acc_1'] for s in SEEDS], comma)
P['g99'] = ' / '.join(comma(sm[s]['test_acc_0_99']) for s in SEEDS)
P['g99_lo'], P['g99_hi'] = comma(min(sm[s]['test_acc_0_99'] for s in SEEDS)), comma(max(sm[s]['test_acc_0_99'] for s in SEEDS))
P['g99_s0'] = comma(sm['seed0']['test_acc_0_99'])
P['g50'] = rng([sm[s]['test_acc_0_5'] for s in SEEDS], comma)
P['g100'] = rng([sm[s]['test_acc_1'] for s in SEEDS], comma)
P['wd0_test'] = fs(sm['seed0_wd0']['final'][4], 3); P['wd0_testloss'] = str(round(sm['seed0_wd0']['final'][2]))
P['f50_99'] = comma(sm['seed0_frac50']['test_acc_0_99']); P['f50_train1'] = comma(sm['seed0_frac50']['train_acc_1'])
P['wd0_train1'] = comma(sm['seed0_wd0']['train_acc_1'])
# test accuracy while memorised: at step 1,000 of each seed
t1k = [next(x[4] for x in WL[s]['log'] if x[0] == 1000) for s in SEEDS]; P['test1k'] = rng(t1k, lambda v: fs(v, 3))
# section 2: embedding spectrum
top6 = lambda sh: sum(sorted(sh)[-6:])
P['we6_s0'] = fs(top6(KS['seed0']['final']['we_share']), 2); P['we6_init'] = rng([top6(KS[s]['init']['we_share']) for s in SEEDS])
P['we6_wd0'] = fs(top6(KS['seed0_wd0']['final']['we_share'])); P['we6_all'] = rng([top6(KS[s]['final']['we_share']) for s in SEEDS])
we0 = KS['seed0']['final']['we_share']; o0 = sorted(range(56), key=lambda i: -we0[i])
P['we_s0_list'] = ', '.join(f'{i + 1} ({round(100 * we0[i])}%)' for i in o0[:6])
P['rand_top6'] = fs(6 / 56)
# section 3: key frequencies
for s in SEEDS: P['key_' + s] = ', '.join(map(str, KS[s]['key']))
P['nkey'] = rng([len(KS[s]['key']) for s in SEEDS], lambda v: str(int(v)))
P['wlshare'] = rng([sum(KS[s]['final']['wl_share'][k - 1] for k in KS[s]['key']) for s in SEEDS])
P['wlmax_init'] = rng([max(KS[s]['init']['wl_share']) for s in SEEDS], lambda v: fs(v, 3))
P['key_f50'] = ', '.join(map(str, KS['seed0_frac50']['key']))
# section 4: the worked example and the sum-of-cosines fit
ex = FI['example']; P['ex_margin'] = fs(ex['margin'], 1); P['ex_second'] = str(ex['top2'][1])
P['ex_logit17'] = fs(ex['logits'][17], 1); P['ex_fit17'] = fs(ex['fit'][17], 1)
P['ex_alpha'] = ', '.join(f'{fs(a, 1)} at k = {k}' for a, k in zip(ex['alpha'], ex['key']))
w25 = ex['waves']['25']; P['w25_8'], P['w25_26'] = fs(w25[8], 4), fs(w25[26], 4)
sumw = [sum(ex['waves'][str(k)][c] for k in ex['key']) for c in range(113)]
P['sum4_17'] = fs(sumw[17], 2); P['sum4_2nd'] = fs(sorted(sumw)[-2], 2); P['sum4_2nd_c'] = str(sorted(range(113), key=lambda c: -sumw[c])[1])
P['fve'] = rng([FI[s]['cos_fve'] for s in SEEDS]); P['fve_s0'] = fs(FI['seed0']['cos_fve'])
P['fve_untr'] = rng([FI['untrained'][s]['cos_fve'] for s in SEEDS], lambda v: fs(v, 3))
for a in ('90', '40', '17', '1'):
    P['ang_m' + a], P['ang_p' + a] = fs(CI['measured'][a], 1), fs(CI['predicted'][a], 1)
P['ang_sum_m'] = fs((CI['measured']['90'] + CI['measured']['40']) % 360, 1)
P['rad_lo'], P['rad_hi'] = fs(CI['radius_min']), fs(CI['radius_max'])
P['neur85'] = rng([FI[s]['neuron_share_85'] for s in SEEDS]); P['neur85_s0'] = str(round(100 * FI['seed0']['neuron_share_85']))
# section 5: restricted and excluded loss at the end
T = lambda k: [FI[s][k] for s in SEEDS]
P['tl'] = f"{sci(min(T('test_loss')))} to {sci(max(T('test_loss')))}"
P['rl'] = f"{sci(min(T('restricted_loss')))} to {sci(max(T('restricted_loss')))}"
P['el'] = rng(T('excluded_loss'), lambda v: fs(v, 1)); P['ea'] = rng(T('excluded_acc'), lambda v: fs(v, 3))
P['ta'] = rng(T('test_acc'), lambda v: fs(v, 3)); P['ra'] = rng(T('restricted_acc'), lambda v: fs(v, 3))
rc = [x for s in SEEDS for x in FI[s]['random_restricted']]
P['rcl'] = rng([x[0] for x in rc], lambda v: fs(v, 2)); P['rca'] = rng([x[1] for x in rc], lambda v: fs(v, 3))
P['mk'] = f"{sci(min(T('mlp_keep_loss')))} to {sci(max(T('mlp_keep_loss')))}"; P['mka'] = rng(T('mlp_keep_acc'), lambda v: fs(v, 3))
P['mn'] = rng(T('mlp_null_loss'), lambda v: fs(v, 2)); P['mna'] = rng(T('mlp_null_acc'), lambda v: fs(v, 3))
P['ln113'] = fs(math.log(113), 2); P['chance'] = fs(1 / 113, 4)
P['s4_test'] = fs(FI['seed4']['test_loss'], 4); P['s4_acc'] = fs(FI['seed4']['test_acc'], 4); P['s4_rl'] = sci(FI['seed4']['restricted_loss'])
P['tl_s0'], P['rl_s0'] = sci(FI['seed0']['test_loss']), sci(FI['seed0']['restricted_loss'])
# section 6: phases (to the nearest 100 steps)
for k in ('mem_end', 'circuit_end', 'cleanup_end', 'restricted_acc_half', 'test_acc_half'):
    P['ph_' + k] = ' / '.join(comma(PH[s][k]) for s in SEEDS)
    P['ph_' + k + '_s0'] = comma(PH['seed0'][k])
P['ph_gap'] = rng([PH[s]['test_acc_half'] - PH[s]['circuit_end'] for s in SEEDS], comma)
P['ph_gap14'] = rng([PH[s]['test_acc_half'] - PH[s]['circuit_end'] for s in SEEDS[1:]], comma)
P['ph_lead'] = rng([PH[s]['test_acc_half'] - PH[s]['restricted_acc_half'] for s in SEEDS], comma)
P['ph_tacc_at_rhalf'] = rng([PH[s]['test_acc_at_restricted_half'] for s in SEEDS])
P['ph_tacc_at_rhalf_s0'] = fs(PH['seed0']['test_acc_at_restricted_half'])
c0 = curves('seed0')['rows']; row = lambda st: next(x for x in c0 if x[0] == st)
P['s0_5000_ra'], P['s0_5000_ta'] = fs(row(5000)[6]), fs(row(5000)[4], 2)
P['s0_circ_share0'], P['s0_circ_share_end'] = fs(CI['frames'][0]['share'], 3), fs(CI['frames'][-1]['share'], 2)
# section 7: weight decay
P['wsq_peak'] = rng([PH[s]['wsq_peak'] for s in SEEDS], comma); P['wsq_final'] = rng([PH[s]['wsq_final'] for s in SEEDS], comma)
P['wsq_cend'] = rng([PH[s]['wsq_at_cend'] for s in SEEDS], comma)
wd = curves('seed0_wd0')['rows']; P['wd0_wsq'] = comma(wd[-1][9]); P['wd0_rl'] = fs(wd[-1][5], 1)
fr = curves('seed0_frac50')['rows']; P['f50_wsq'] = comma(fr[-1][9])
P['wd0_trainloss'] = sci(wd[-1][1])
P['tl_peak'] = rng([max(x[2] for x in curves(s)['rows']) for s in SEEDS], lambda v: fs(v, 0))
P['tl_peak_s0'] = fs(max(x[2] for x in c0), 1); P['tl_peak_s0_step'] = comma(max(c0, key=lambda x: x[2])[0])
# the identity on (90, 40) at k = 25 (calculated, not measured)
w = 2 * math.pi * 25 / 113; ca, sa, cb, sb = math.cos(w * 90), math.sin(w * 90), math.cos(w * 40), math.sin(w * 40)
for k_, v_ in dict(ca=ca, sa=sa, cb=cb, sb=sb, cab=ca * cb - sa * sb, sab=sa * cb + ca * sb, c17=math.cos(w * 17), s17=math.sin(w * 17),
                  cacb=ca * cb, sasb=sa * sb).items():
    P['id_' + k_] = fs(v_, 3).replace('-', '&minus;')
ANIM = [0, 200, 1500, 5000, 7000, 8000, 9000, 12000, 40000]
csh = {f['step']: f['share'] for f in CI['frames']}; cor = {f['step']: f['order'] for f in CI['frames']}
for st in ANIM:
    x = row(st); P[f'a{st}_ta'], P[f'a{st}_ra'], P[f'a{st}_tra'] = fs(x[4], 2), fs(x[6], 2), fs(x[3], 2)
    P[f'a{st}_el'], P[f'a{st}_tl'], P[f'a{st}_sh'] = fs(x[7], 2) if x[7] >= 0.01 else sci(x[7]), fs(x[2], 1) if x[2] >= 0.1 else sci(x[2]), fs(csh[st], 3)
    P[f'a{st}_or'] = fs(cor[st], 2); P[f'a{st}_rl'] = fs(x[5], 2) if x[5] >= 0.01 else sci(x[5]); P[f'a{st}_w'] = comma(round(x[9]))
D_ANIM = ANIM
P['ord_ctl'] = rng(list(CI['control_order'].values()))
P['wlfve'] = rng([FI[s]['wl_fve'] for s in SEEDS], lambda v: fs(v, 3))
# Advanced
P['pizza'] = rng([FI[s]['pizza_share']['share'] for s in SEEDS]); P['pz_lo'] = fs(FI['seed0']['pizza_share']['group_min'], 1)
P['pz_hi'] = fs(FI['seed0']['pizza_share']['group_max'], 1); P['pz_mean'] = fs(FI['seed0']['pizza_share']['mean'], 1)
P['pz_min_all'] = rng([FI[s]['pizza_share']['group_min'] / FI[s]['pizza_share']['group_max'] for s in SEEDS])
P['s1_23'] = fs(KS['seed1']['final']['wl_share'][22], 3); P['s1_27'] = fs(KS['seed1']['final']['wl_share'][26], 3)
P['s1_rl'], P['s1_tl'] = sci(FI['seed1']['restricted_loss']), sci(FI['seed1']['test_loss'])
P['n_down'] = str(sum(FI[s]['restricted_loss'] < FI[s]['test_loss'] for s in SEEDS))
P['pz_share_s0'] = fs(FI['seed0']['pizza_share']['share'])
P['init25'] = fs(KS['seed0']['init']['wl_share'][24], 4); P['init2nd'] = fs(sorted(KS['seed0']['init']['wl_share'])[-2], 4)
wdsh = KS['seed0_wd0']['final']['wl_share']; P['wd0_top'] = ', '.join(str(i + 1) for i in sorted(range(56), key=lambda i: -wdsh[i])[:4])
P['wd0_topsh'] = fs(max(wdsh), 3)
# added after review round 1 (out/extra.json from extra.py; out/wd_*.json from wd_sweep.py)
EX = J('extra.json')
P['s0_wsq_final'] = comma(c0[-1][9]); P['a0_tl2'] = fs(row(0)[2], 2)
tie = [c for c, v in EX['tie'][1:] if abs(v - EX['tie'][1][1]) < 1e-9]; P['sum4_tie'] = ' and '.join(map(str, sorted(tie)))
P['s1_keyshare'] = fs(sum(KS['seed1']['final']['wl_share'][k - 1] for k in KS['seed1']['key']))
P['s0_1718'] = fs(we0[16] + we0[17])
dip = [x for x in c0 if x[0] > PH['seed0']['circuit_end'] and x[7] < math.log(113)]
P['dip_start'], P['dip_end'], P['dip_12k'] = comma(dip[0][0]), comma(dip[-1][0]), fs(row(12000)[7], 2)
P['s0_acc9000'] = fs(row(9000)[4], 3)
P['rcl_min'] = fs(min(x[0] for x in rc), 3); P['ln113_3'] = fs(math.log(113), 3)
P['ord_rand'], P['ord_rand95'] = fs(CI['random_order']['mean'], 2), fs(CI['random_order']['p95'], 2)
P['mna_x'] = rng([a * 113 for a in T('mlp_null_acc')], lambda v: str(int(round(v))))
P['fve_wd0'] = fs(EX['cos_fit_wd0'], 3)
tf = EX['restricted_trainfit']; P['rl_tf'] = f"{sci(min(v['loss'] for v in tf.values()))} to {sci(max(v['loss'] for v in tf.values()))}"
P['ra_tf'] = rng([v['acc'] for v in tf.values()], lambda v: fs(v, 3))
P['col17'], P['cols_all'] = fs(EX['col17'], 3), fs(EX['cols_all'], 3)
att = [h for s_ in SEEDS for h in EX['attn'][s_]]; even = [h for h in att if h[2] < 0.01]
P['att_even_n'] = str(len(even)); P['att_n'] = str(len(att)); P['att_ab'] = rng([x for h in even for x in h[:2]], lambda v: fs(v, 2))
P['att_eq'] = rng([h[2] for h in att], lambda v: fs(v, 3))
P['att_uneven'] = rng([u for s_ in SEEDS for u in EX['attn'][s_ + '_uneven']], lambda v: fs(v, 2))
P['flat_s0'] = fs(EX['flat'], 4)
wew = KS['seed0_wd0']['final']['we_share']; P['we_wd0_top'] = ', '.join(str(i + 1) for i in sorted(range(56), key=lambda i: -wew[i])[:4])
wdf = sorted(f for f in os.listdir(OUT) if f.startswith('wd_') and f.endswith('_cuda.json'))
if wdf:
    WD = [J(f) for f in wdf]
    for d in WD:
        P[f"wdsw_{d['wd']:g}_s{d['seed']}".replace('.', 'p')] = comma(d['test_acc_0_99']) if d['test_acc_0_99'] else 'never'
    P['wdsw_n'] = str(len(WD))
    W01 = [d for d in WD if abs(d['wd'] - 0.1) < 1e-9]; W1 = [d for d in WD if abs(d['wd'] - 1.0) < 1e-9 and d['seed'] == 0]
    P['wd01_final'] = rng([d['final'][4] for d in W01]); P['wd01_never'] = str(sum(d['test_acc_0_99'] is None for d in W01))
    P['wd01_seeds'] = ', '.join(str(d['seed']) for d in sorted(W01, key=lambda d: d['seed']))
    if W1: P['wd1_repro'] = comma(W1[0]['test_acc_0_99'])
# the verdict rule (verdicts.py): a table for the closed aside, and the ranges the text quotes
import verdicts
def vf(v, x):
    if v['log'] or (0 < abs(x) < 0.001): return sci(x)
    return comma(x) if abs(x) >= 100 else fs(x, 3)
def vg(v, x): return f"{x:.2f} (log10)" if v['log'] else vf(dict(v, log=False), x)
vr = []
for v in verdicts.V:
    a = vf(v, v['a_lo']) if v['a_lo'] == v['a_hi'] else f"{vf(v, v['a_lo'])} to {vf(v, v['a_hi'])}"
    b = vf(v, v['b_lo']) if v['b_lo'] == v['b_hi'] else f"{vf(v, v['b_lo'])} to {vf(v, v['b_hi'])}"
    res = ('counts' if v['counts'] else 'cannot tell') + ('; against a fixed number' if v['fixed'] else '') + ('; paired, per seed' if v['paired'] else '') + ('; one run' if v['one_run'] else '')
    vr.append(f"<tr><td>{v['name']}</td><td>{v['a']}: {a}</td><td>{v['b']}: {b}</td><td class=\"n\">{vg(v, v['gap'])}</td><td class=\"n\">{vg(v, v['spread'])}</td><td>{res}</td></tr>")
P['verdict_rows'] = '\n'.join(vr)
P['wl_untr_same'] = rng([sum(KS[s]['init']['wl_share'][k - 1] for k in KS[s]['key']) for s in SEEDS])
VD = {v['name']: v for v in verdicts.V}
vo = VD["order score at step 0 in seed 0's frequency-25 plane"]; P['ord_gap'], P['ord_spread'] = fs(vo['gap']), fs(vo['spread'])
vrh = VD['held-out accuracy at the step the key waves alone first get half right']; P['rh_acc'] = rng([vrh['a_lo'], vrh['a_hi']])
json.dump(P, open(os.path.join(OUT, 'prose.json'), 'w'), indent=0)

# figure data
D = {}
D['acc'] = {run: [[x[0], r(x[3], 3), r(x[4], 3)] for x in WL[run]['log'] if x[0] > 0] for run in SEEDS + VARS}
D['g99'] = {run: sm[run]['test_acc_0_99'] for run in SEEDS + VARS}
D['we'] = {'seed0': [r(x, 4) for x in KS['seed0']['final']['we_share']], 'init': [r(x, 4) for x in KS['seed0']['init']['we_share']],
           'wd0': [r(x, 4) for x in KS['seed0_wd0']['final']['we_share']]}
D['wl'] = {s: [r(x, 4) for x in KS[s]['final']['wl_share']] for s in SEEDS}; D['key'] = {s: KS[s]['key'] for s in SEEDS}
D['ex'] = dict(a=ex['a'], b=ex['b'], ans=ex['answer'], key=ex['key'], alpha=ex['alpha'], logits=ex['logits'], fit=ex['fit'],
               waves=ex['waves'], circle=CI['frames'][-1]['xy'], measured=CI['measured'])
D['fin'] = {s: dict(test=FI[s]['test_loss'], rest=FI[s]['restricted_loss'], excl=FI[s]['excluded_loss'],
                    rand=[x[0] for x in FI[s]['random_restricted']], keep=FI[s]['mlp_keep_loss'], null=FI[s]['mlp_null_loss'],
                    test_acc=FI[s]['test_acc'], rest_acc=FI[s]['restricted_acc'], excl_acc=FI[s]['excluded_acc'],
                    keep_acc=FI[s]['mlp_keep_acc'], null_acc=FI[s]['mlp_null_acc'], fve=FI[s]['cos_fve'],
                    neur=FI[s]['neuron_share_85'], pizza=FI[s]['pizza_share'], alpha=FI[s]['alpha'], key=FI[s]['key'])
            for s in SEEDS + ['seed0_frac50']}
D['ph'] = PH; D['anim'] = D_ANIM
sub = lambda rows: [[x[0], float(f'{x[1]:.3g}'), float(f'{x[2]:.3g}'), r(x[4], 3), float(f'{x[5]:.3g}'), float(f'{x[7]:.3g}'), round(x[9])] for x in rows]
D['cur'] = {run: sub(curves(run)['rows']) for run in SEEDS + VARS}   # step, train loss, test loss, test acc, restricted, excluded, sum sq
D['circ'] = [dict(step=f['step'], share=f['share'], order=f['order'], xy=[[r(v, 2) for v in p] for p in f['xy']]) for f in CI['frames']]
s = '// written by src/l9/make_l9_data.py from src/l9/out/*.json and src/world/out/modadd_*.json; do not edit by hand\nwindow.IT9D=' + json.dumps(D, separators=(',', ':')) + ';\n'
open(os.path.join(HERE, '..', 'parts', '22_js_it9_data.js'), 'w').write(s)
print('prose keys', len(P), '| data bytes', len(s))
