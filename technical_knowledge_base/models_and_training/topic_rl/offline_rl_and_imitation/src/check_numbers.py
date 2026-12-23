"""Check that the numbers the Reading tab quotes match src/l7_numbers.json (written by l7_numbers.py from the course's world).
Run from anywhere: python3 check_numbers.py. Exit 1 on a mismatch. Each check: a value from the json, how the prose writes it."""
import json, math, re, sys
from html.parser import HTMLParser
from pathlib import Path
here = Path(__file__).parent
N = json.loads((here / 'l7_numbers.json').read_text())

class Read(HTMLParser):  # the text of div#t-read
    def __init__(s): super().__init__(); s.d = 0; s.out = []
    def handle_starttag(s, t, a):
        if s.d: s.d += t == 'div'
        elif t == 'div' and dict(a).get('id') == 't-read': s.d = 1
    def handle_endtag(s, t):
        if s.d and t == 'div': s.d -= 1
    def handle_data(s, x):
        if s.d: s.out.append(x)
r = Read(); r.feed((here.parent / 'index.html').read_text()); text = re.sub(r'\s+', ' ', ''.join(r.out))

def f(v, d=2):
    s = f'{v:,.{d}f}' if d else f'{round(v):,}'
    return s.replace('-', '−')
L2, BC, DG = N['log2'], N['bc'], N['dagger']['rounds']
Q3 = N['cql_review']['a3_Q']
soft = lambda q: [math.exp(x) / sum(math.exp(y) for y in q) for x in q]
SH = soft(Q3); PEN = [-0.1 * math.log(x) for x in SH]                             # CQL's penalty at a3 for each possible logged move
CP = N['cql_pass_a3']; V1 = CP['logged'][0]      # one real pass at a3: its first logged right, and right's total rise and fall
checks = [
 ('expert return', f(N['expert']['V_start'], 0)),
 ('log 1 pairs', f(N['log1']['pairs'], 0) + ' of them'),
 ('BC value', f(BC['V_start'])),
 ('BC all labelled', f(BC['all_cells_labelled']['V_start'])),
 ('BC sample walk return', f(BC['walk']['return'], 0)),
 ('BC falls per walk', f(BC['falls'], 3).replace('0.', '0.', 1)),
 ('BC share of walks that fall', f"{BC['p_fall'] * 100:.1f}% fall at least once"),
 ('BC share of walks that leave the data', f"{BC['p_leave'] * 100:.1f}% of the clone's walks step into at least one cell without data"),
 ('BC sampled mean', f(BC['sampled']['mean_return'])),
 ('DAgger round 1 walks', '(returns ' + ', '.join(f(x, 0) for x in DG[0]['rollout_returns'][:-1]) + ' and ' + f(DG[0]['rollout_returns'][-1], 0) + ')'),
 ('DAgger round 2 walks', '(returns ' + ', '.join(f(x, 0) for x in DG[1]['rollout_returns'][:-1]) + ' and ' + f(DG[1]['rollout_returns'][-1], 0) + ')'),
 ('DAgger round 3 walks', '(' + ', '.join(f(x, 0) for x in DG[2]['rollout_returns'][:-1]) + ' and ' + f(DG[2]['rollout_returns'][-1], 0) + ')'),
 ('DAgger round 1 cells', 'b3, c3, d3 and e3' if sorted(DG[0]['new_cells']) == ['b3', 'c3', 'd3', 'e3', 'f1'] else 'CELLS CHANGED'),
 ('DAgger round 2 cells', 'reach a1' if DG[1]['new_cells'] == ['a1'] else 'CELLS CHANGED'),
 ('DAgger round 3 cells', 'reach b1 and d1' if sorted(DG[2]['new_cells']) == ['b1', 'd1'] else 'CELLS CHANGED'),
 ('DAgger cells labelled', f"the log covers {DG[1]['cells_labelled']} cells"),
 ('DAgger final cells', f"{DG[-1]['cells_labelled']} cells are labelled"),
 ('labelled clone extra moves', ': ' + f(BC['all_cells_labelled']['moves'] - 9) + ' extra moves per walk, and ' + f(BC['all_cells_labelled']['falls'], 3) + ' falls per walk at 99 each (' + f(99 * BC['all_cells_labelled']['falls'])),
 ('CQL a3 shares by hand', 'shares are ' + ', '.join(str(round(x * 100)) + '%' for x in N['cql_review']['a3_softmax_share'][:3]) + ' and ' + str(round(N['cql_review']['a3_softmax_share'][3] * 100)) + '%'),
 ('CQL penalty, up logged', '0.1 × −log 0.457 = ' + f(PEN[0], 3) if round(SH[0], 3) == 0.457 else 'SHARE CHANGED'),
 ('CQL penalty, right logged', '0.1 × −log 0.335 = ' + f(PEN[3], 3) if round(SH[3], 3) == 0.335 else 'SHARE CHANGED'),
 ('CQL visit: before', 'up {}, down {}, left {} and right {}'.format(*(f(x) for x in V1['before']))),
 ('CQL visit: target', 'target is −1 − ' + f(-1 - V1['target']) + ' = ' + f(V1['target'])),
 ('CQL visit: Q-learning update', 'from ' + f(V1['before'][3]) + ' to ' + f(V1['after_q'])),
 ('CQL visit: shares', 'shares are ' + ', '.join(f'{x * 100:.0f}%' for x in V1['share'][:3]) + f" and {V1['share'][3] * 100:.0f}%, and the penalty is 0.1 × −log {V1['share'][3]:.3f} = {V1['penalty']:.3f}"),
 ('CQL visit: pushes', 'up by {:.3f}, down by {:.3f}, left by {:.3f}, right by {:.3f}'.format(*(0.05 * x for x in V1['share'])) + f". The logged move, right, is also pulled up by 0.05, so its net change is +{0.05 * (1 - V1['share'][3]):.3f}. The penalty falls to {V1['penalty_after']:.3f}"),
 ('CQL pass: split of the rise', f"raise it by {CP['rise']:.2f}" + ' ({:.2f} from the Q-learning steps towards the target, {:.2f} from CQL'.format(sum(v['after_q'] - v['before'][3] for v in CP['logged']), sum(v['after'][3] - v['after_q'] for v in CP['logged']))),
 ('CQL pass: rise and fall', f"the small pushes of the other {CP['visits'] - len(CP['logged'])} lower it by {-CP['fall']:.2f}"),
 ('BC loss of a clone that knows nothing', '= ' + f(-math.log(1 / 4)) + ', and so does'), ('BC loss at 0.9', '= ' + f(-math.log(.9), 3)),
 ('CQL a3 target', 'target, about −7.63' if abs(-1 + max(N['cql']['runs']['0.1']['Q']['b3']) + 7.63) < 0.005 else 'TARGET CHANGED'),
 ('edge moves from five walks', 'from five different walks' if L2['walks_with_edge_moves'] == 5 else 'WALKS CHANGED'),
 ('DAgger round 2', f(DG[1]['V_start'])),
 ('DAgger final', f(DG[-1]['V_start'])),
 ('log 2 moves', f(sum(L2['visits'].values()), 0) + ' moves'),
 ('log 2 falls', str(L2['falls']) + ' of them falls'),
 ('logger value', f(L2['V_logger'])),
 ('log 2 mean', f(L2['mean_return'])),
 ('BC on log 2', f(N['bc_log2']['V_start'])),
 ('log 2 worst', f(L2['worst_return'], 0)),
 ('log 2 pairs tried', f"{L2['pairs_tried']} of the {L2['pairs_all']}"),
 ('naive passes', f"After {N['naive']['passes']} passes"),
 ('naive belief', '= ' + f(N['naive']['believed_start'], 0)),
 ('low-start passes', f"after {N['naive_low_start']['passes']} passes it believes " + f(N['naive_low_start']['believed_start'], 0)),
 ('constrained passes', f"After {N['constrained']['passes']} passes"),
 ('constrained Q(a4, up)', 'is now ' + f(N['constrained']['Q']['a4'][0], 0)),
 ('CQL b3 left', f(N['cql']['runs']['0.1']['Q']['b3'][2])),
 ('CQL b3 up', f(N['cql']['runs']['0.1']['Q']['b3'][0])),
 ('CQL b3 right', f(N['cql']['runs']['0.1']['Q']['b3'][3])),
 ('CQL b3 down', f(N['cql']['runs']['0.1']['Q']['b3'][1])),
 ('CQL b3 left, twice the passes', f(N['cql']['b3_left_after_twice_the_passes'])),
 ('IQL V(a3)', f(N['iql']['0.9']['V']['a3'])),
 ('CQL a3 up', f(N['cql_review']['a3_Q'][0])), ('CQL a3 right', f(N['cql_review']['a3_Q'][3])), ('CQL a3 right share', f"a share of {round(N['cql_review']['a3_softmax_share'][3] * 100)}% for right (value " + f(N['cql_review']['a3_Q'][3]) + f") and {round(N['cql_review']['a3_softmax_share'][0] * 100)}% for up"),
 ('a3 visits', f"of a3's {N['cql_review']['a3_visits']} logged visits"),
 ('CQL b3 left after 12,000', f(N['cql_review']['b3_left_after_4x_passes'])),
 ('CQL tried values settled', 'by more than 0.002' if N['cql_review']['largest_change_of_a_tried_value_3000_to_6000'] < 0.002 else 'TRIED VALUES MOVE'),
 ('IQL V(b3)', '<V>(b3) = ' + f(N['iql']['0.9']['V']['b3']) if False else 'the fall (' + f(N['iql']['0.9']['Q']['b3'][1]) + ')' + f(N['iql']['0.9']['V']['b3'])),
 ('IQL b3 right', 'right once (' + f(N['iql']['0.9']['Q']['b3'][3]) + ')'), ('IQL b3 up', 'up 6 times (' + f(N['iql']['0.9']['Q']['b3'][0]) + ')'), ('IQL b3 down', f(N['iql']['0.9']['Q']['b3'][1])),
 ('IQL tau 0.5 V(a4)', 'V(a4) = ' + f(N['iql_tau05_V_a4'])),
 ('constrained true values', 'up from a3 −8, right from b3 −5' if N['constrained_a3_b3']['a3'][0] == -8 and N['constrained_a3_b3']['b3'][3] == -5 else 'TRUE VALUES CHANGED'),
 ('constrained up from b3', 'really −7' if N['constrained_a3_b3']['b3'][0] == -7 else 'CHANGED'),
 ('IQL a3 up', f(N['iql']['0.9']['Q']['a3'][0])),
 ('IQL a3 down', f(N['iql']['0.9']['Q']['a3'][1])),
 ('IQL a3 left', f(N['iql']['0.9']['Q']['a3'][2])),
 ('IQL a3 right', f(N['iql']['0.9']['Q']['a3'][3])),
 ('IQL a3 average', f(N['iql_a3_mean'])),
 ('IQL tau 0.99 a3 right', f(N['iql']['0.99']['Q']['a3'][3])),
 ('IQL tau 0.99 a3 up', f(N['iql']['0.99']['Q']['a3'][0])),
 ('a3 counts', 'up 53 times, down 6, left 4, right 2' if L2['counts']['a3'] == [53, 6, 4, 2] else 'COUNTS CHANGED'),
]
bad = 0
for name, s in checks:
    if s not in text: bad += 1; print('NOT FOUND', name, repr(s))
for lab, w in (('constrained walk', N['constrained']['walk']['cells']), ('CQL walk', N['cql']['runs']['0.1']['walk']['cells']), ('IQL walk', N['iql']['0.9']['walk']['cells'])):
    s = ' '.join(w)
    if s not in text: bad += 1; print('NOT FOUND', lab, repr(s))
for t in ('0.5', '0.7', '0.9', '0.99'):
    if N['iql'][t]['walk']['cells'] != N['iql']['0.9']['walk']['cells']: bad += 1; print('IQL tau', t, 'walks a different path: the prose says all tau give the same walk')
if N['cql']['runs']['1.0']['walk']['cells'] != N['cql']['runs']['0.1']['walk']['cells']: bad += 1; print('CQL 1.0 walks a different path')
W = N['cql_review']['small_alpha_walks']
if not (W['0.01']['return'] == -7 and W['0.03']['return'] == -7 and W['0.001']['loops'] and W['0.003']['loops'] and N['cql_review']['walk_after_4x_passes']['return'] == -9): bad += 1; print('CQL dial: the walks quoted in the aside changed')
if N['cql']['walk_after_twice_the_passes']['cells'] != N['cql']['runs']['0.1']['walk']['cells']: bad += 1; print('CQL after twice the passes walks a different path: the row-2 result depends on where training stops')
print(f'check_numbers: {len(checks) + 3} quoted (and 7 walk agreements), {bad} problems'); sys.exit(1 if bad else 0)
