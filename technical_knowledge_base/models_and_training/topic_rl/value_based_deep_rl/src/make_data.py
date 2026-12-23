"""Writes parts/26_js_l4_data.js (window.L4D) and fills.json (the run numbers quoted in the text, put in place of
@@KEY@@ by build.sh) from big_room_out.json (big_room_dqn.py) and lesson_numbers.json (lesson_numbers.py). Run by build.sh; never edit the data part by hand."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
B = json.load(open(os.path.join(HERE, 'big_room_out.json')))
L = json.load(open(os.path.join(HERE, 'lesson_numbers.json')))

r2 = lambda v: None if v is None else round(v, 2)
runs = {}
for arm, rs in B['runs'].items():
    runs[arm] = [{'seed': r['seed'],
                  'step': [m['step'] for m in r['log']],
                  'rms': [r2(m['rms']) for m in r['log']],
                  'maxabs': [r2(m['maxabs']) for m in r['log']],
                  'bias': [r2(m['bias']) for m in r['log']],
                  'reach': [r2(m['reach']) for m in r['log']],
                  'a1': [m['a1'] for m in r['log']]} for r in rs]
snaps = {arm: {str(k): v for k, v in B['runs'][arm][0]['snaps'].items()} for arm in ('naive', 'dqn')}
probes = {arm: B['runs'][arm][0]['probes'] for arm in ('dqn', 'double')}
D = {'cells': B['room']['cells_names'], 'Vstar': B['room']['V_star'], 'walls': B['room']['walls'],
     'sup': {k: B['supervised'][k] for k in ('seen', 'unseen', 'rms_seen', 'rms_unseen', 'rms_unseen_wall', 'rms_unseen_open', 'n_unseen_wall', 'seen_cells', 'V_net')},
     'chase': B['chase'], 'chase_frozen': B['chase_frozen'],
     'batch_naive': B.get('batch_naive'), 'batch_dqn': B.get('batch_dqn'),
     'walk': json.load(open(os.path.join(HERE, 'dqn_walk.json'))), 'runs': runs, 'config': B['config'], 'toy': L}   # the maps' snapshots and the probes stay in big_room_out.json



# ---- the run numbers quoted in the text: fills.json, {KEY: html}, put in place of @@KEY@@ by build.sh ----
def num(v, d=2):
    s = ('{:,.%df}' % d).format(v)
    return s.replace('-', '−')


def big(v):
    # a large |Q| in words: 2,629 or 9.9 million or 1.9 × 10^8
    if v < 1e5:
        return num(v, 0)
    if v < 1e8:
        return num(v / 1e6, 1) + ' million'
    e = len(str(int(v))) - 1
    return num(v / 10 ** e, 1) + ' × 10<sup>%d</sup>' % e


R = B['runs']
last = lambda r: r['log'][-1]
worst = lambda r: max(m['maxabs'] for m in r['log'])
first_a1 = lambda r: next((m['step'] for m in r['log'] if m['a1'] == 60), None)
pct = lambda v: '%d%%' % round(100 * v)
a1s = lambda r: str(last(r)['a1']) if last(r)['a1'] is not None else 'no'
seeds3 = lambda arm, f: ', '.join(f(r) for r in R[arm])
NAMES = {'naive': 'Neither (naive)', 'replay': 'Replay only', 'target': 'Target network only', 'dqn': 'Both: DQN', 'double': 'Double DQN'}
F = {}
F['TORCH'] = B['config']['torch']; F['NUMPY'] = B['config']['numpy']
blown = lambda r: worst(r) > 1000
nv = R['naive']
F['NAIVE_SUMMARY'] = ('in all three runs it passed far beyond any true value: the largest |<i>Q</i>| reached %s, %s and %s.'
                      % tuple(big(worst(r)) for r in nv))
cnt = lambda b: len(set(b))
F['BATCH_NAIVE'] = ('its 32 moves start in only %d different cells: the end of one walk, cut at the 100-move limit after pacing between g13 and g14 (22 of the 32 moves), then the start of the next, h8 to h12, i12 and j12.' % cnt(B['batch_naive']))
rp = R['replay']
nb = [r for r in rp if blown(r)]; ok = [r for r in rp if not blown(r)]
F['REPLAY_SUMMARY'] = ('%s of the three runs still blew up (largest |<i>Q</i>| %s)%s' % (
    {0: 'none', 1: 'one', 2: 'two', 3: 'all'}[len(nb)], ' and '.join(big(worst(r)) for r in nb),
    (', and the third did not blow up to millions, though its largest |<i>Q</i>|, %s, was still %d times the true maximum of 61; it learned the room only roughly (final RMS error %s, the greedy walk, always taking the largest Q, reaching t20 from %s of the cells).'
     % (big(worst(ok[0])), round(worst(ok[0]) / 61), num(last(ok[0])['rms']), pct(last(ok[0])['reach']))) if len(ok) == 1 else '.'))
tg = R['target']
F['TARGET_SUMMARY'] = ('In all three runs the values stayed in range (largest |<i>Q</i>| %s), but the final RMS error was %s, the greedy walk reached t20 from only %s of the cells, and never from a1.'
                       % (seeds3('target', lambda r: num(worst(r), 0)), seeds3('target', lambda r: num(last(r)['rms'])), seeds3('target', lambda r: pct(last(r)['reach']))))
d1 = R['dqn'][0]
pr = d1['probes']
DOWN = 1
for st in ('20500', '40500'):
    F['P' + st[:2]] = num(pr[st]['online']['a1'][DOWN])
F['P20N'] = str((20500 - 1000) // 1000); F['P40N'] = str((40500 - 1000) // 1000)


def row(arm, final=True):
    rs = R[arm]
    return ('<tr><td>%s</td><td class="n">%s</td><td class="n">%s</td><td class="n">%s</td><td class="n">%s</td></tr>'
            % (NAMES[arm], seeds3(arm, lambda r: num(last(r)['rms']) if last(r)['rms'] < 1000 else big(last(r)['rms'])), seeds3(arm, lambda r: big(worst(r))),
               seeds3(arm, lambda r: pct(last(r)['reach'])), seeds3(arm, a1s)))
F['RUN_TABLE'] = '\n'.join(row(a) for a in ('naive', 'replay', 'target', 'dqn'))
n60 = sum(1 for r in R['dqn'] if last(r)['a1'] == 60)
F['DQN_A1'] = {3: 'all', 2: 'two', 1: 'one', 0: 'none'}[n60]
mean = lambda xs: sum(xs) / len(xs)
late = lambda r: mean([m['bias'] for m in r['log'] if m['step'] > 100000])
early = lambda r: mean([m['bias'] for m in r['log'] if 20000 <= m['step'] <= 60000])
F['SUM_TABLE'] = '\n'.join('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % x for x in [
    ('Naive', 'the latest 32 moves', 'the network itself', 'blew up in all three runs (largest |<i>Q</i>| ' + seeds3('naive', lambda r: big(worst(r))) + ')'),
    ('Replay only', '32 drawn from 10,000', 'the network itself', 'blew up in %s of three' % {0: 'none', 1: 'one', 2: 'two', 3: 'all'}[len(nb)]),
    ('Target network only', 'the latest 32 moves', 'a copy, every 1,000 updates', 'in range, but RMS error ' + seeds3('target', lambda r: num(last(r)['rms'], 1)) + '; never found a1\'s route'),
    ('DQN', '32 drawn from 10,000', 'a copy, every 1,000 updates', 'RMS error ' + seeds3('dqn', lambda r: num(last(r)['rms'])) + ' (under one move)'),
    ('Double DQN', '32 drawn from 10,000', 'online picks, copy scores', 'RMS error ' + seeds3('double', lambda r: num(last(r)['rms'])) + '; 60 moves from a1 in every run')])
F['ADV_TABLE'] = '\n'.join('<tr><td>%s</td><td>%d</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (
    NAMES[arm], r['seed'], num(last(r)['rms']) if last(r)['rms'] < 1000 else big(last(r)['rms']), big(worst(r)), ('+' if last(r)['bias'] >= 0 else '') + num(last(r)['bias']),
    pct(last(r)['reach']), a1s(r) + ('' if first_a1(r) is None else ' (first at move %s)' % num(first_a1(r), 0)))
    for arm in ('naive', 'replay', 'target', 'dqn', 'double') for r in R[arm])

# ---- section 7: the expected max of noisy estimates (lesson_numbers.py), and the bias of the two runs ----
EM = L['e_max']
F['EMAX_STEPS'] = '\n'.join([
    '<li><b>Setup: moves that are all worth the same.</b> A guest example, not the room: <i>m</i> moves whose true values are all 0, and an estimate of each that is off by a random error, as likely up as down (normally distributed, standard deviation 1). Each estimate on its own is right on average.</li>',
    '<li><b>The max of the estimates.</b> The bars: how far, on average, the largest of the <i>m</i> estimates sits above the truth. One move: 0. Two: %s. Four, as in the room: %s. Ten: %s. The more moves, the larger the bias, because the max collects whichever error is largest.</li>' % (num(EM['2']), num(EM['4']), num(EM['10'])),
    '<li><b>Pick with one set of estimates, score with another.</b> Now let one set of estimates choose the move and a second set, with independent errors, give its value. The choice cannot favour the second set\'s errors, so the value is right on average: 0 for every <i>m</i> (the flat line). This is Double DQN\'s idea.</li>',
    '<li><b>On the big room.</b> The average over the 354 cells of max<sub><i>a</i></sub> q̂(<i>s</i>, <i>a</i>) − <i>V</i><sub>*</sub>(<i>s</i>), every 1,000 moves, for DQN (blue) and Double DQN (green), three runs each. The high start, near +29, is not the max\'s doing: the network starts near 0, above every true value. The max\'s bias is the much smaller part left once the values have settled.</li>'])
F['EMAX4'] = num(EM['4']); F['EMAX3'] = num(EM['3']); F['EMAX10'] = num(EM['10'])
sg = lambda v: ('+' if v >= 0 else '') + num(v)
lowest = lambda r: min(m['bias'] for m in r['log'])
first = lambda r: r['log'][0]['bias']
F['DOUBLE_SUMMARY'] = ('Step 4 of the figure tracks it, and on this room the max\'s bias is hidden under a larger effect. Both versions start far above the truth, about +29 at the first check; that has nothing to do with the max: the network starts near 0, above every true value (−1 to −61). They come down as the values sink about one per copy (section 5), undershoot the truth (the mean error turns negative between moves 34,000 and 48,000 and is deepest around 62,000 to 69,000), and settle near it. The undershoot is far from the goal, not near it: in DQN\'s run (seed 1) at move 80,000 the cells within 40 moves of the goal were within about 3 of the truth, while those 51 to 60 moves out were 10 to 17 below; at move 40,000 the band 21 to 30 moves out was up to 11 below while cells 41 or more out were still above; the other runs show the same pattern, less cleanly (the deepest undershoot at move 80,000 is 41 to 60 moves out in all six). Likely, cells far from the goal keep sinking past their own true values along with their sinking neighbours (shared weights), and come back up as correct values spread outward from the goal. Over the last 20,000 moves Double DQN was a little lower than DQN in two of three runs, and slightly below the truth in two (Double DQN can underestimate, as van Hasselt 2010 and van Hasselt, Guez and Silver (2015, published 2016) note), but the difference is small next to the swings.')
F['DOUBLE_ASIDE'] = ('<details class="dl-chk dl-why"><summary><b>The bias run by run</b></summary><div>About %s at the first check, after 1,000 moves, in every run. Lowest: DQN %s, Double DQN %s. Mean over the last 20,000 moves: DQN %s, Double DQN %s. At the last check Double DQN found the 60-move route from a1 in all three runs (RMS error %s) and DQN in %s, too few runs to call that a difference.</div></details>'
                     % ('+' + num(round(first(R['dqn'][0])), 0), seeds3('dqn', lambda r: num(lowest(r), 1)), seeds3('double', lambda r: num(lowest(r), 1)),
                        seeds3('dqn', lambda r: sg(late(r))), seeds3('double', lambda r: sg(late(r))),
                        seeds3('double', lambda r: num(last(r)['rms'])), F['DQN_A1']))
D['emax'] = [EM[str(m)] for m in range(1, 11)]
VS = dict(zip(B['room']['cells_names'], B['room']['V_star']))
SV = dict(zip(B['room']['cells_names'], B['supervised']['V_net']))
for c in ('a1', 'e5', 'g5', 'j10'):
    F['SUP_' + c.upper()] = num(SV[c], 1)
    F['ERR_' + c.upper()] = num(abs(SV[c] - VS[c]), 1)
F['VS_J10'] = num(VS['j10'], 0)
C0, C10, CF10 = B['chase'][0], B['chase'][10], B['chase_frozen'][10]
F['C_Q0'] = num(C0['Q']); F['C_Y0'] = num(C0['y']); F['C_Q10'] = num(C10['Q']); F['C_Y10'] = num(C10['y']); F['CF_Q10'] = num(CF10['Q'])
F['W_PLAIN'] = '%.4f' % D['walk']['loss_plain']
F['P20S'] = '20,500'; F['P40S'] = '40,500'
json.dump(F, open(os.path.join(HERE, 'fills.json'), 'w'), indent=1, ensure_ascii=False)
out = os.path.join(HERE, 'parts', '26_js_l4_data.js')
with open(out, 'w') as f:
    f.write('// written by src/make_data.py from big_room_out.json and lesson_numbers.json; do not edit by hand\n')
    f.write('window.L4D=' + json.dumps(D, separators=(',', ':')) + ';\n')
print('data part:', os.path.getsize(out), 'bytes')
