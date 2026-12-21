"""Recompute every derived number the page quotes and write inputs/recompute.json.

  python3 recompute.py      (build.sh runs it; exits 1 if a check that should agree does not)

Inputs: tables.json (mk_tables.py) and the numbers the paper prints in its text and appendices (each quoted below with its
section). Each check: id, what, paper (the printed value, or None for a number derived here), ours, where, result ('agrees',
'derived' or 'differs, explained'; a plain 'differs' fails the build). Rounding is half-up at the printed precision.
"""
import json, math, os, sys
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
T = {t['key']: t for t in json.load(open(os.path.join(HERE, 'tables.json')))}
C = []


def rnd(x, d):
    return float(Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP))


def chk(i, what, paper, ours, where, tol=1e-9, d=None, note=''):
    if d is not None and isinstance(ours, (int, float)) and not isinstance(ours, bool): ours = rnd(ours, d)
    if isinstance(ours, list) and d is not None: ours = [rnd(x, d) for x in ours]
    if paper is None: res = 'derived'
    elif isinstance(paper, (list, str, bool)): res = 'agrees' if paper == ours else 'differs'
    else: res = 'agrees' if abs(paper - ours) <= tol + 1e-12 else 'differs'
    if res == 'differs' and note: res = 'differs, explained'
    C.append(dict(id=i, what=what, paper=paper, ours=ours, where=where, result=res, note=note))


def row(key, name):
    for r in T[key]['rows']:
        if r['cells'][0] == name: return r['v'][1:]
    raise KeyError((key, name))


# ---- Terminal-Bench 2.1, three sizes (§6.2, Figure 4)
base, fix, art = row('tb_main', 'Base model'), row('tb_main', 'Fixed-task RL'), row('tb_main', 'ArtRL')
SIZES = ['9B', '35B-A3B', '122B-A10B']
gain_art = [a - b for a, b in zip(art, base)]
gain_fix = [f - b for f, b in zip(fix, base)]
chk('gain_art', 'ArtRL gain over the base model at 9B, 35B-A3B, 122B-A10B (points)', None, gain_art, 'derived from Figure 4', d=1)
chk('gain_fix', 'Fixed-task RL gain over the base model, same sizes (points)', None, gain_fix, 'derived from Figure 4', d=1)
chk('gain_ratio', 'ArtRL gain over fixed-task RL gain, same sizes ("more than doubling" at 9B)', None, [a / f for a, f in zip(gain_art, gain_fix)], 'derived', d=2)
chk('gain_ratio_9b_gt2', 'At 9B the ArtRL gain is more than twice the fixed-task gain (abstract)', True, gain_art[0] > 2 * gain_fix[0], 'abstract, §2')
chk('margin', 'ArtRL minus fixed-task RL, same sizes (points)', None, [a - f for a, f in zip(art, fix)], 'derived', d=1)
TMAX = 26.5
chk('tmax_gap', 'ArtRL 9B minus Tmax-9B (points)', 13.7, art[0] - TMAX, '§2, §6.2', d=1)
chk('tmax_gain_ratio', 'ArtRL 9B gain over Tmax-9B gain ("over 4x")', None, gain_art[0] / (TMAX - base[0]), 'derived; the paper prints "over 4x"', d=2)
chk('small_beats_large', '9B ArtRL above 35B-A3B base and 35B-A3B fixed-task RL; 35B-A3B ArtRL above 122B-A10B base', True, art[0] > base[1] and art[0] > fix[1] and art[1] > base[2], '§6.2')
OFF = 30.3
chk('offline_gap', 'ArtRL 9B minus offline difficulty filtering (points)', 9.9, art[0] - OFF, '§6.2, Appendix M.3', d=1)
chk('offline_kept', 'Seeds kept by offline filtering: 1,235 minus the 631 dropped', None, 1235 - 631, 'derived from §6.2')
chk('offline_rollouts', 'Extra rollouts for offline filtering: 12 per seed task', 14820, 12 * 1235, 'Appendix M.3')
chk('sft_gap', 'ArtRL 9B minus the best SFT variant (31.5) (points)', 8.7, art[0] - 31.5, 'Appendix M.1', d=1)
chk('masked_gap', 'ArtRL minus the masked task author at step 300, 9B (points)', None, art[0] - 32.6, 'derived from §6.5', d=1)
chk('author_gaps', 'Opus 5.5 author minus GPT-5.6 author; Qwen3.8-27B author minus fixed-task RL (points, 9B)', None, [art[0] - 37.1, 35.1 - fix[0]], 'derived from §6.5', d=1)

# ---- pass@k (Table M.3, Appendix M.2)
pk_b, pk_f, pk_a = row('tb_passk', 'Base model'), row('tb_passk', 'Fixed-task RL'), row('tb_passk', 'ArtRL')
chk('passk_art_lead', 'ArtRL lead over the initial model at pass@20 and pass@32 (points)', [7.8, 6.8], [pk_a[1] - pk_b[1], pk_a[2] - pk_b[2]], 'Appendix M.4', d=1)
chk('passk_fix_lead', 'Fixed-task RL lead over the initial model at pass@20 and pass@32 (points)', [3.4, 3.4], [pk_f[1] - pk_b[1], pk_f[2] - pk_b[2]], 'Appendix M.4', d=1)
chk('pass5_gaps', 'pass@5: ArtRL minus fixed-task RL, fixed-task RL minus base (points)', None, [pk_a[0] - pk_f[0], pk_f[0] - pk_b[0]], 'derived from Appendix M.2', d=1)

# ---- held out and other harnesses (§6.3)
hb, hf, ha = row('held_9b', 'Base model'), row('held_9b', 'Fixed-task RL'), row('held_9b', 'ArtRL')
chk('held_margin', 'ArtRL minus fixed-task RL on SWE-bench Pro V2, AutomationBench, AIME 2025, HLE (points, 9B)', None, [a - f for a, f in zip(ha, hf)], 'derived from §6.3', d=1)
chk('autob_ratio', 'AutomationBench full pass, ArtRL over base ("more than doubles")', None, ha[1] / hb[1], 'derived from §6.3', d=2)
cb, cf, ca = row('harness', 'Base model')[1], row('harness', 'Fixed-task RL')[1], row('harness', 'ArtRL')[1]
chk('codex_margin', 'Codex harness: ArtRL minus fixed-task RL (top of "+5.2 to +10.8")', 10.8, ca - cf, '§2, §6.3', d=1)
chk('codex_fix_gain', 'Codex harness: fixed-task RL minus base (points)', None, cf - cb, 'derived', d=1)

# ---- learning signal (§4, Appendix E)
m = lambda p, k=12: 1 - p ** k - (1 - p) ** k
chk('m_02', 'Probability a group of 12 is mixed at solve rate 0.2 (and 0.8): at least 0.93', True, m(0.2) >= 0.93 and m(0.8) >= 0.93, 'Appendix E')
chk('m_02_val', 'm(0.2) for k = 12', None, m(0.2), 'derived', d=3)
chk('m_002', 'Probability a group of 12 is mixed at solve rate 0.02 ("roughly one draw out of five")', None, m(0.02), 'derived', d=3)
chk('m_half', 'm(0.5) for k = 12', None, m(0.5), 'derived', d=4)
chk('wasted', 'Stalled groups that stay stalled one epoch later: 1 minus 24.4% and 1 minus 19.2% (%)', [76, 81], [100 - 24.4, 100 - 19.2], 'Appendix E', d=0)

# ---- training dynamics (§6.4, Appendix M.5)
chk('epoch_steps', 'Steps per epoch: 1,235 seeds over 32 tasks a step (about 39)', 39, 1235 / 32, 'Appendix D', d=0)
chk('epochs', 'Epochs in 300 steps (about 8)', 8, 300 / (1235 / 32), 'Appendix D', d=0)
chk('buffer', 'Groups in flight: 32 tasks times a lag of 5 steps', 160, 32 * 5, 'Appendix B')

# ---- ablations (Table F.1, §6.5)
ib = [r['v'][1] for r in T['inband']['rows']]
chk('inband_step', 'InBand step gains as each design is added', [1.22, 1.11, 1.30], [ib[1] / ib[0], ib[2] / ib[1], ib[3] / ib[2]], 'Table F.1', d=2)
chk('inband_cum', 'InBand cumulative gains', [1.22, 1.35, 1.75], [ib[1] / ib[0], ib[2] / ib[0], ib[3] / ib[0]], 'Table F.1', d=2)
chk('async_ratio', 'Synchronous median step (33 min) over ArtRL\'s 416.5 s ("about 5x")', None, 33 * 60 / 416.5, 'derived from §6.5', d=1)
chk('async_cost', 'ArtRL median step minus fixed-task RL\'s (s)', None, 416.5 - 419.6, 'derived from §6.5', d=1)

# ---- seed pipeline (Appendix D)
chk('seed_removed', 'Candidates removed by audit and replay: 5,431 minus 3,303', 2128, 5431 - 3303, 'Appendix D')
chk('seed_removed_pct', 'Removed share (%)', 39.2, 100 * 2128 / 5431, 'Appendix D', d=1)
chk('seed_kept_pct', 'Execution-verified share (%)', 60.8, 100 * 3303 / 5431, 'Appendix D', d=1)
chk('static_excl', 'Excluded by the static audit: 949 plus 696', 1645, 949 + 696, 'Appendix D.1')
chk('static_pct', 'Static audit: excluded and static-clean shares (%)', [30.3, 69.7], [100 * 1645 / 5431, 100 * 3786 / 5431], 'Appendix D.1', d=1)
chk('stage2', 'Static-clean minus stage-2 removals', 3303, 3786 - 483, 'Appendix D.2')
chk('decontam', 'Sampled minus decontaminated', 1235, 1250 - 15, 'Appendix D.3')
chk('decontam_pct', 'Decontaminated share of the 1,250 (%)', 1.2, 100 * 15 / 1250, 'Appendix D.3', d=1)

# ---- cost (Appendix N)
gpuh = 128 * 420 * 300 / 3600
chk('gpu_hours', 'GPU-hours: 128 GPUs, 420 s a step, 300 steps', 4480, gpuh, 'Appendix N', d=0)
chk('gpu_cost', 'GPU cost at $6.88 per GPU-hour (K$)', 30.8, gpuh * 55.04 / 8 / 1000, 'Appendix N', d=1)
chk('total_cost', 'Total: 30.8 + 4.6 + 1.9 (K$)', 37.3, 30.8 + 4.6 + 1.9, 'Appendix N', d=1)
chk('agent_share', 'Coding agents over GPUs plus sandboxes (%; "about 5%")', None, 100 * 1.9 / (30.8 + 4.6), 'derived from Appendix N', d=1)
chk('agent_per', 'Coding agents per step and per rewrite ($)', [6.3, 0.86], [rnd(1900 / 300, 1), rnd(1900 / 2216, 2)], 'Appendix N')
chk('rewrites', 'Rewrites attempted: 1,001 harder plus 1,215 easier', 2216, 1001 + 1215, 'Appendix N')
chk('sandbox_step', 'Rollout sandboxes per step (131,374 over 300)', 438, 131374 / 300, 'Appendix N', d=0)

# ---- sampling noise of one Terminal-Bench 2.1 reading (derived; not in the paper)
se = lambda p, n: 100 * math.sqrt(p * (1 - p) / n)
lo = [se(a / 100, 89 * 5) for a in art]
hi = [se(a / 100, 89) for a in art]
chk('se_lo', 'One standard error of an avg@5 reading if every task were equally hard, sqrt(p(1-p)/445), at ArtRL\'s three scores (points)', None, lo, 'derived', d=1)
chk('se_hi', 'One standard error if every task were all-or-nothing, sqrt(p(1-p)/89), same scores (points)', None, hi, 'derived', d=1)

n = len(C)
out = dict(n=n, agree=sum(c['result'] == 'agrees' for c in C), derived=sum(c['result'] == 'derived' for c in C),
           explained=sum(c['result'] == 'differs, explained' for c in C), differs=sum(c['result'] == 'differs' for c in C), checks=C)
json.dump(out, open(os.path.join(HERE, 'inputs', 'recompute.json'), 'w'), indent=1, ensure_ascii=False)
for c in C:
    if c['result'] == 'differs': print('DIFFERS', c)
print({k: v for k, v in out.items() if k != 'checks'})
sys.exit(1 if out['differs'] else 0)
