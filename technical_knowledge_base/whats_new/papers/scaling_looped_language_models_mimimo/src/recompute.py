"""Recompute every derived number the page quotes and write inputs/recompute.json.

  python3 recompute.py      (build.sh runs it; exits 1 if a check that should agree does not)

Inputs: tables.json (Tables E.1 to E.3, mk_tables.py) and the numbers the paper prints in its text and appendices (each
quoted below with its section). Each check: id, what, paper (the printed value, or None for a number derived here), ours,
where, result ('agrees', 'derived' or 'differs, explained'; a plain 'differs' fails the build). Rounding is half-up with exact
decimals at the printed precision. The paper says "differences quoted in the text are computed before rounding" (Table E.1's
caption), so a difference of the printed values can miss the printed difference by 0.001; those carry that reason.
"""
import json, math, os, sys
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
T = {t['key']: t for t in json.load(open(os.path.join(HERE, 'tables.json')))}
C = []
ROUNDED = 'the paper computes differences before rounding; ours are from the printed three-decimal values'


def rnd(x, d):
    return float(Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP))


def chk(i, what, paper, ours, where, tol=1e-9, d=None, note=''):
    if d is not None and isinstance(ours, (int, float)) and not isinstance(ours, bool): ours = rnd(ours, d)
    if paper is None: res = 'derived'
    elif isinstance(paper, (list, str, bool)): res = 'agrees' if paper == ours else 'differs'
    else: res = 'agrees' if abs(paper - ours) <= tol + 1e-12 else 'differs'
    if res == 'differs' and note: res = 'differs, explained'
    C.append(dict(id=i, what=what, paper=paper, ours=ours, where=where, result=res, note=note))


def S(key, model):
    """The series of one model in one table, by checkpoint (None where not run)."""
    for r in T[key]['rows']:
        if r['cells'][0] == model: return r['v'][1:]
    raise KeyError((key, model))


V, UP, ET, ML, LL, L18 = 'Vanilla', 'Upcycling', 'Expert-tied loop', 'Model loop', 'Layer loop', '18-layer model'
E = -1  # the last checkpoint (87B in the SFT run, 162B in the 12-layer runs)

# ---- parameters (Appendix A; §2)
TOTAL, ADD_ET, ADD_UP, ADD_UP_EXP, NGRAM = 708.9, 5.26, 271.0, 265.8, 139
chk('p_et_pct', 'Expert-tied loop: added parameters, 5.26B of 708.9B (%)', 0.74, 100 * ADD_ET / TOTAL, 'Appendix A', d=2)
chk('p_up_pct', 'Upcycling: added parameters, 271.0B of 708.9B (%)', 38.2, 100 * ADD_UP / TOTAL, 'Appendix A', d=1)
chk('p_ratio', 'Upcycling adds this many times the loop\'s parameters ("one-fiftieth")', None, ADD_UP / ADD_ET, 'derived from Appendix A', d=1)
chk('p_exp_share', 'Routed experts as a share of the looped block (%; "98%")', 98, 100 * ADD_UP_EXP / ADD_UP, '§2, Appendix A', d=0)
chk('p_block_rest', 'Everything but the routed experts in the block, 271.0B − 265.8B (B; the loop\'s extra copy is 5.26B)', None, ADD_UP - ADD_UP_EXP, 'derived', d=1)
chk('p_exp_layer', 'Routed experts per looped layer, 265.8B / 22 (B)', None, ADD_UP_EXP / 22, 'derived', d=2)
chk('p_exp_one', 'One routed expert, 265.8B / 22 / 384 (M)', None, ADD_UP_EXP / 22 / 384 * 1000, 'derived', d=1)
chk('p_rest_layer', 'Per-pass parts of one looped layer, 5.26B / 22 (M)', None, ADD_ET / 22 * 1000, 'derived', d=0)
extra_active = ADD_ET + ADD_UP_EXP * 8 / 384
chk('p_active_extra', 'Active parameters added per token by the second pass: 5.26B per-pass parts + 8/384 of 265.8B experts (B)', None, extra_active, 'derived (assumes every per-pass weight is active)', d=1)
chk('p_active_ratio', 'Active parameters per token, looped over unlooped: (24 + that) / 24', None, (24 + extra_active) / 24, 'derived', d=2)
chk('p_upc_exp_frac', 'Upcycling: added routed experts over the whole model (%)', None, 100 * ADD_UP_EXP / TOTAL, 'derived', d=1)
chk('p_ngram_frac', 'Hashed n-gram tables and encoders as a share of the 708.9B (%)', None, 100 * NGRAM / TOTAL, 'derived from Appendix A ("about 139B")', d=0)

# ---- compute (§2, Appendix A)
chk('layers_looped', 'Layer executions per token with layers 2 to 23 run twice, 47 + 22', 69, 47 + len(range(2, 24)), '§2')
chk('exec_ratio', 'Layer executions, looped over unlooped, 69 / 47 ("about 1.5x")', 1.5, 69 / 47, 'Appendix A', d=1)
chk('exec_ratio3', 'The same ratio to three decimals', None, 69 / 47, 'derived', d=3)
chk('step_over', 'Measured step time over the layer-execution ratio, 1.7 / (69/47)', None, 1.7 / (69 / 47), 'derived from Appendix A', d=2)
tps = 64 * 2 ** 20
chk('sft_tps', 'SFT tokens per step, 64 × 2^20 (M)', 67, tps / 1e6, 'Appendix A', d=0)
chk('sft_total', 'SFT tokens at step 1300 (B)', 87, 1300 * tps / 1e9, 'Appendix A', d=0)
chk('sft_ll', 'Layer loop\'s last checkpoint, step 1000 (B)', 67, 1000 * tps / 1e9, 'Appendix A', d=0)
chk('cpt_total', '12-layer runs: 2416 steps of 2048 × 2^15 tokens (B)', 162, 2416 * 2048 * 2 ** 15 / 1e9, 'Appendix C', d=0)
chk('cpt_reads', '12-layer runs: 85% of 162.1B from a subset of about 20B, readings', 6.9, 0.85 * 2416 * 2048 * 2 ** 15 / 1e9 / 20, 'Appendix C', d=1)
chk('cpt_lr', 'Continued-pretraining peak over the pretraining peak, 1.5e-3 / 2.66e-3', 0.56, 1.5e-3 / 2.66e-3, 'Appendix C', d=2)

# ---- the SFT run (Table E.1)
v, et, up, ml, ll = (S('sft_val', m) for m in (V, ET, UP, ML, LL))
tv, tet, tup, tml = (S('sft_train', m) for m in (V, ET, UP, ML))
hv, het, hup, hml, hll = (S('sft_held', m) for m in (V, ET, UP, ML, LL))
chk('val_et', 'Validation loss after 87B, expert-tied loop (text)', 0.571, et[E], '§3, Table E.1')
chk('val_up', 'Validation loss after 87B, upcycling (text)', 0.573, up[E], '§3, Table E.1')
chk('val_ml', 'Validation loss after 87B, model loop (text)', 0.582, ml[E], '§3, Table E.1')
chk('val_v', 'Validation loss after 87B, vanilla (text)', 0.643, v[E], '§3, Table E.1')
chk('held_four', 'Held-out loss after 87B: loop, upcycling, model loop, vanilla (text)', [1.699, 1.702, 1.71, 1.756], [het[E], hup[E], hml[E], hv[E]], '§3, Table E.1')
chk('val_gain', 'Validation: vanilla minus loop after 87B', 0.072, v[E] - et[E], '§4.1', d=3)
chk('val_gain_pct', 'Validation: that gain over vanilla\'s loss (%)', 11, 100 * (v[E] - et[E]) / v[E], 'abstract, §4.1', d=0)
chk('train_gap', 'Training: loop minus vanilla after 87B', 0.014, tet[E] - tv[E], '§4.1', d=3)
chk('held_gain', 'Held-out: vanilla minus loop after 87B', 0.057, hv[E] - het[E], '§4.1', d=3)
chk('held_gain_pct', 'Held-out: that gain over vanilla\'s loss (%)', 3.2, 100 * (hv[E] - het[E]) / hv[E], '§4.1', d=1)
chk('held_gain_ml', 'Held-out: vanilla minus model loop after 87B', 0.046, hv[E] - hml[E], '§4.1', d=3)
chk('up_fit', 'Training: loop minus upcycling after 87B ("a closer fit ... by 0.017")', 0.017, tet[E] - tup[E], '§3', d=3)
chk('val_up_gap', 'Validation: upcycling minus loop after 87B', None, up[E] - et[E], 'derived', d=3)
chk('held_up_gap', 'Held-out: upcycling minus loop after 87B', None, hup[E] - het[E], 'derived', d=3)
chk('val_ml_gap', 'Validation: model loop minus loop after 87B', None, ml[E] - et[E], 'derived', d=3)
chk('v_min_at', 'Vanilla\'s validation minimum is at its first checkpoint, 27B', True, v.index(min(v)) == 0, '§4.1')
chk('v_rise', 'Vanilla\'s validation rise from its minimum to 87B', 0.082, v[E] - min(v), '§4.1', d=3, note=ROUNDED)
chk('et_rise', 'Loop\'s validation rise from its minimum to 87B', 0.042, et[E] - min(et), '§4.1', d=3)
diff_tr = [a - b for a, b in zip(tet, tv)]
chk('cross', 'Loop minus vanilla in training loss at the five checkpoints: below, below, above, above, above', [True, True, False, False, False], [d_ < 0 for d_ in diff_tr], '§4.1 ("crosses above ... at about 46B", from a smoothed curve)')
chk('cross_tr', 'Loop minus vanilla, training loss, 27B to 87B', None, [rnd(x, 3) for x in diff_tr], 'derived')
chk('cross_val', 'Loop minus vanilla, validation loss, 27B to 87B', None, [rnd(a - b, 3) for a, b in zip(et, v)], 'derived')
chk('cross_held', 'Loop minus vanilla, held-out loss, 27B to 87B', None, [rnd(a - b, 3) for a, b in zip(het, hv)], 'derived')
chk('ll_gain', 'Validation at 67B: vanilla minus layer loop', 0.027, v[3] - ll[3], '§3', d=3)
chk('ml_gain67', 'Validation at 67B: vanilla minus model loop', 0.053, v[3] - ml[3], '§3', d=3, note=ROUNDED)
B3 = [('sft_deepswe', 3), ('sft_autob', 3), ('sft_internal', 3)]
chk('ll_behind', 'At 67B the layer loop is behind the model loop on all three benchmarks', True, all(S(k, LL)[i] < S(k, ML)[i] for k, i in B3), '§3')
chk('et_val_every', 'Loop\'s validation and held-out losses below the model loop\'s at every SFT checkpoint', True, all(a < b for a, b in zip(et, ml)) and all(a < b for a, b in zip(het, hml)), '§3')
chk('et_bench_ml', 'After 87B the loop is ahead of the model loop on all three benchmarks', True, all(S(k, ET)[E] > S(k, ML)[E] for k, _ in B3), '§3')
chk('et_val_lowest', 'From 40B on, the loop has the lowest validation loss of all models (strictly)', True, all(et[i] < min(x[i] for x in (v, up, ml) if x[i] is not None) for i in range(1, 5)), '§3')
chk('et_held_lowest', 'From 40B on, the loop has the lowest held-out loss of all models (strictly, at the printed precision)', True, all(het[i] < min(x[i] for x in (hv, hup, hml)) for i in range(1, 5)), '§3',
    note='at 40B the loop and upcycling both print 1.702; the claim holds only before rounding')
chk('et_held_tie40', 'Held-out at 40B: loop and upcycling', None, [het[1], hup[1]], 'derived')

# benchmarks: whole numbers of rollouts (Appendix B: DeepSWE 113 tasks x 3, AutomationBench 600 x 1, internal 200 x 3)
NR = {'sft_deepswe': 339, 'sft_autob': 600, 'sft_internal': 600}


def k_of(p, n):
    k = round(p * n / 100)
    return k if rnd(100 * k / n, 1) == p else None


ok = all(k_of(x, n) is not None for key, n in NR.items() for r in T[key]['rows'] for x in r['v'][1:] if x is not None)
chk('grain', 'Every pass rate in Table E.1 is a whole number of rollouts (339, 600, 600)', True, ok, 'Appendix B')
K = {(key, m): k_of(S(key, m)[E], n) for key, n in NR.items() for m in (V, ET, UP, ML)}
chk('k_deepswe', 'DeepSWE passing rollouts of 339 after 87B: vanilla, loop, upcycling, model loop', None, [K[('sft_deepswe', m)] for m in (V, ET, UP, ML)], 'derived')
chk('pp_low', 'Loop minus vanilla, AutomationBench (points; the abstract\'s low end)', 8.5, S('sft_autob', ET)[E] - S('sft_autob', V)[E], 'abstract', d=1)
chk('pp_high', 'Loop minus vanilla, DeepSWE, from whole rollouts: (149 − 78) / 339 (points; the abstract\'s high end)', 20.9, 100 * (K[('sft_deepswe', ET)] - K[('sft_deepswe', V)]) / 339, 'abstract', d=1)
chk('pp_high_printed', 'The same from the printed rates, 44.0 − 23.0', None, S('sft_deepswe', ET)[E] - S('sft_deepswe', V)[E], 'derived', d=1)
chk('pp_int', 'Loop minus vanilla, internal benchmark (points)', None, S('sft_internal', ET)[E] - S('sft_internal', V)[E], 'derived', d=1)
chk('pp_ml', 'Loop minus model loop, DeepSWE (points)', 6.8, S('sft_deepswe', ET)[E] - S('sft_deepswe', ML)[E], '§3', d=1)
chk('pp_up', 'Loop minus upcycling: DeepSWE, AutomationBench, internal (points)', None, [rnd(S(k, ET)[E] - S(k, UP)[E], 1) for k, _ in B3], 'derived')


def se(p1, p2, n):  # standard error of a difference of two pass rates, rollouts treated as independent (a lower bound: rollouts of one task are correlated)
    p1, p2 = p1 / 100, p2 / 100
    return 100 * math.sqrt((p1 * (1 - p1) + p2 * (1 - p2)) / n)


for nm, key, a, b in (('se_v', 'sft_deepswe', ET, V), ('se_v_ab', 'sft_autob', ET, V), ('se_v_int', 'sft_internal', ET, V), ('se_ml', 'sft_deepswe', ET, ML), ('se_up', 'sft_deepswe', ET, UP), ('se_up_ab', 'sft_autob', ET, UP), ('se_up_int', 'sft_internal', ET, UP)):
    pa, pb = S(key, a)[E], S(key, b)[E]
    s = se(pa, pb, NR[key])
    chk(nm, '%s, %s against %s: binomial standard error of the difference (points), and the gap in standard errors' % (key[4:], a, b), None, [rnd(s, 1), rnd((pa - pb) / s, 1)], 'derived')
chk('ds_wobble', 'DeepSWE from 67B to 87B: upcycling and model loop (points; upcycling also fell 42.8 to 41.3 from 54B to 67B)', None, [rnd(S('sft_deepswe', UP)[E] - S('sft_deepswe', UP)[3], 1), rnd(S('sft_deepswe', ML)[E] - S('sft_deepswe', ML)[3], 1)], 'derived')
chk('d_grain', 'Appendix D: 18.6% and 5.1% of 113 × 5 = 565 rollouts are whole numbers', True, k_of(18.6, 565) is not None and k_of(5.1, 565) is not None, 'Appendix D')

# tokens (§5; Figure 9, numbers printed in the text)
TOK = {'DeepSWE': (83, 122), 'AutomationBench': (7.8, 8.8), 'Internal': (49, 77)}
BOTH = {'DeepSWE': (70, 104), 'AutomationBench': (6.8, 8.0), 'Internal': (34, 54)}
REQ = {'DeepSWE': (123, 185), 'Internal': (66, 103)}
chk('tok_cut', 'Fewer tokens per rollout: DeepSWE, AutomationBench, internal (%)', [32, 11, 36], [rnd(100 * (1 - a / b), 0) for a, b in TOK.values()], '§5')
chk('both_cut', 'Fewer tokens per passing rollout on tasks both solve (%)', [32, 14, 38], [rnd(100 * (1 - a / b), 0) for a, b in BOTH.values()], '§5',
    note='recomputed from the printed token counts (70K, 104K; 6.8K, 8.0K; 34K, 54K), which are rounded; the paper divides the unrounded means')
chk('req_cut', 'Fewer requests per rollout: DeepSWE, internal (%; "about a third")', None, [rnd(100 * (1 - a / b), 0) for a, b in REQ.values()], 'derived')
chk('tok_per_req', 'Tokens per request, loop and vanilla: DeepSWE, then internal', None, [rnd(83000 / 123, 0), rnd(122000 / 185, 0), rnd(49000 / 66, 0), rnd(77000 / 103, 0)], 'derived')
R = 69 / 47
chk('exec_roll', 'Layer executions per rollout, loop over vanilla: tokens ratio × 69/47 (DeepSWE, AutomationBench, internal)', None, [rnd(a / b * R, 2) for a, b in TOK.values()], 'calculated')
chk('exec_both', 'The same on tasks both solve', None, [rnd(a / b * R, 2) for a, b in BOTH.values()], 'calculated')
chk('both_n', 'Tasks both models solve: 47 of 113, 170 of 600, 98 of 200 (%)', None, [rnd(100 * 47 / 113, 0), rnd(100 * 170 / 600, 0), rnd(100 * 98 / 200, 0)], 'derived')

# ---- the 12-layer runs (Tables E.2 and E.3)
cv, cup, cet, cml, cll = (S('cpt_val', m) for m in (V, UP, ET, ML, LL))
ctv, ctup, ctet = (S('cpt_train', m) for m in (V, UP, ET))
chk('cpt_fit', 'Continued pretraining: upcycling\'s training loss below the loop\'s at the end', 0.092, ctet[E] - ctup[E], '§4.2', d=3)
chk('cpt_up_val', 'Continued pretraining: upcycling minus vanilla, validation on the repeated sources', 0.020, cup[E] - cv[E], '§4.2', d=3)
chk('cpt_et_val', 'Continued pretraining: vanilla minus loop, the same', 0.060, cv[E] - cet[E], '§4.2', d=3)
chk('cpt_track', 'Continued pretraining: upcycling minus loop, validation on the repeated sources, by reading', None, [rnd(a - b, 3) for a, b in zip(cup, cet)], 'derived')
ch = {m: S('cpt_held', m) for m in (V, UP, ET, ML, LL)}; co = {m: S('cpt_val_other', m) for m in (V, UP, ET, ML, LL)}
chk('cpt_up_held', 'Continued pretraining: held-out loss minus vanilla\'s, upcycling and loop', None, [rnd(ch[UP][E] - ch[V][E], 3), rnd(ch[ET][E] - ch[V][E], 3)], 'derived')
chk('cpt_up_other', 'Continued pretraining: validation on other sources minus vanilla\'s, upcycling and loop', None, [rnd(co[UP][E] - co[V][E], 3), rnd(co[ET][E] - co[V][E], 3)], 'derived')
sv, s18, set_, sml, sll = (S('scratch_val', m) for m in (V, L18, ET, ML, LL))
chk('sc_fit', 'From scratch: training loss of the 18-layer model and of the loop', [0.729, 0.851], [S('scratch_train', L18)[E], S('scratch_train', ET)[E]], '§4.2')
chk('sc_18_val', 'From scratch: 18-layer minus vanilla, validation on the repeated sources', 0.106, s18[E] - sv[E], '§4.2', d=3, note=ROUNDED)
chk('sc_loops', 'From scratch: vanilla minus each loop, the same (layer, expert-tied, model; printed range 0.020 to 0.053)', [0.020, 0.053], [rnd(sv[E] - sll[E], 3), rnd(sv[E] - sml[E], 3)], '§4.2', note=ROUNDED)
chk('sc_et', 'From scratch: vanilla minus the expert-tied loop, the same', None, sv[E] - set_[E], 'derived', d=3)
chk('sc_ml_ahead', 'From scratch: the model loop ahead of the expert-tied loop at the end, validation on the repeated sources', 0.016, set_[E] - sml[E], '§3', d=3, note=ROUNDED)
sh = {m: S('scratch_held', m) for m in (V, L18, ET)}; so = {m: S('scratch_val_other', m) for m in (V, L18, ET)}
chk('sc_18_held', 'From scratch: held-out and other-source validation minus vanilla\'s, 18-layer model', None, [rnd(sh[L18][E] - sh[V][E], 3), rnd(so[L18][E] - so[V][E], 3)], 'derived')
chk('sc_et_held', 'From scratch: held-out and other-source validation minus vanilla\'s, expert-tied loop', None, [rnd(sh[ET][E] - sh[V][E], 3), rnd(so[ET][E] - so[V][E], 3)], 'derived')
ok = all(all(a < b for a, b in zip(S(r + '_' + k, ML), S(r + '_' + k, LL))) for r in ('cpt', 'scratch') for k in ('val', 'val_other', 'held'))
chk('ml_over_ll', 'Model loop below the layer loop in both validation losses and held-out at all six checkpoints of both 12-layer runs', True, ok, '§3')
ok = all(all(a < b for a, b in zip(S('cpt_' + k, ET), S('cpt_' + k, ML))) for k in ('val', 'val_other', 'held'))
chk('et_over_ml_cpt', 'Continued pretraining: loop below the model loop in both validation losses and held-out at all six checkpoints', True, ok, '§3')
chk('end_pairs', 'End of each run, validation minus vanilla (repeated sources for 12-layer): loop then untied same depth, SFT, continued, scratch', None,
    [rnd(et[E] - v[E], 3), rnd(up[E] - v[E], 3), rnd(cet[E] - cv[E], 3), rnd(cup[E] - cv[E], 3), rnd(set_[E] - sv[E], 3), rnd(s18[E] - sv[E], 3)], 'derived (Figure 8c)')

out = dict(n=len(C), agree=sum(c['result'] == 'agrees' for c in C), derived=sum(c['result'] == 'derived' for c in C),
           explained=sum(c['result'] == 'differs, explained' for c in C), differs=sum(c['result'] == 'differs' for c in C), checks=C)
json.dump(out, open(os.path.join(HERE, 'inputs', 'recompute.json'), 'w'), indent=1, ensure_ascii=False)
for c in C:
    if c['result'] != 'agrees' or '-v' in sys.argv: print(c['result'], c['id'], c['ours'], c['paper'])
print('recompute: %d checks, %d agree, %d derived, %d differ with a reason, %d differ' % (out['n'], out['agree'], out['derived'], out['explained'], out['differs']))
sys.exit(1 if out['differs'] else 0)
