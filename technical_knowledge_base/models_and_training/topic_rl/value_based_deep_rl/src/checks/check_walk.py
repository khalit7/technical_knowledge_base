"""Section 6's iteration (dqn_walk.json) recomputed without PyTorch, and the numbers the text quotes found in it.
Run from src/ with the repo's Python: python3 checks/check_walk.py"""
import json, re, sys
w = json.load(open('dqn_walk.json')); O = json.load(open('big_room_out.json')); bad = []
def ok(c, what):
    if not c: bad.append(what)
near = lambda a, b, e=2e-4: abs(a - b) < e
ok(w['s'] == O['batch_dqn'], 'the minibatch is section 4\'s'); ok(len(w['s']) == 32, '32 rows')
for j in range(32):
    ok(near(w['max'][j], max(w['next_q'][j])), 'max %d' % j)
    y = w['r'][j] + (1 - w['done'][j]) * w['max'][j]; ok(near(y, w['y'][j]), 'y %d' % j)
    ok(near(w['y'][j] - w['q'][j], w['err'][j]), 'err %d' % j); ok(near(w['err'][j] ** 2, w['sq'][j]), 'sq %d' % j)
    d = w['online_next_q'][j]; ok(near(w['r'][j] + (1 - w['done'][j]) * w['next_q'][j][d.index(max(d))], w['y_double'][j]), 'double %d' % j)
    ok(w['y_double'][j] <= w['y'][j] + 1e-6, 'double above dqn %d' % j)
ok(near(sum(w['sq']) / 32, w['loss']), 'loss'); ok(near(sum((a - b) ** 2 for a, b in zip(w['y'], w['q1'])) / 32, w['loss1']), 'loss after')
ok(all(b < a for a, b in zip(w['q'], w['q1'])), 'every prediction sinks'); ok(round(max(a - b for a, b in zip(w['q'], w['q1'])), 2) == 0.03, 'by up to 0.03')
ok(0.47 < w['sq'][18] / sum(w['sq']) < 0.53, 'row 19 is half'); ok(sum(a - b > 5e-5 for a, b in zip(w['y'], w['y_double'])) == 16, '16 rows lower')
ok(w['loss_plain'] < w['loss'] < w['loss1'], 'plain step lowers, Adam raises')
t = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', open('../index.html').read())); m = w['move']; f = lambda v, k=2: ('%.*f' % (k, v)).replace('-', '−')
c = O['chase']; Q = [
 'θ outputs {}, {}, {} and {} for up, down, left and right'.format(*map(f, m['q'])), '= ({}, {}, −1, {}, {})'.format(m['s'], m['a'], m['s2'], m['done']),
 'stored %d moves ago, the oldest %s' % (min(w['age']), format(max(w['age']), ',')), 'θ− outputs {}, {}, {} and {}'.format(*map(f, w['next_q'][0])),
 'y = −1 − %s = %s' % (f(-w['max'][0]), f(w['y'][0])), 'for row 1, %s against the label %s, an error y − q̂ of +%s and a square of %s' % (f(w['q'][0], 3), f(w['y'][0], 3), f(w['err'][0], 3), f(w['sq'][0], 3)),
 '(right from n14: label %s, prediction %s)' % (f(w['y'][18]), f(w['q'][18])),
 'mean of the 32 squares, %s' % f(w['loss'], 4), 'its label would be %s, not %s' % (f(w['y_next'][1]), f(w['y'][1])), 'update %s' % format(w['updates'], ','),
 'from %s to %s; one plain gradient step with' % (f(w['loss'], 4), f(w['loss1'], 4)), 'lowered it to %s' % f(w['loss_plain'], 4),
 'down %d times and up %d times' % (w['push_down'], w['push_n'] - w['push_down']),
 'row 19 down by %s; this batch, pulling it up, cut that to %s' % (f(-w['coast'][18], 3), f(w['q'][18] - w['q1'][18], 3)),
 "right's %s, so y = %s" % (f(w['next_q'][14][3]), f(w['y'][14])), '(%s, against %s for right)' % (f(w['online_next_q'][14][1]), f(w['online_next_q'][14][3])),
 'for down is %s, so y = %s' % (f(w['next_q'][14][1]), f(w['y_double'][14])),
 'is %s.' % f((c[0]['y'] - c[0]['Q']) ** 2), '= +%s: a higher Q' % f(-2 * (c[0]['y'] - c[0]['Q'])), 'The loss is now %s.' % f((c[1]['y'] - c[1]['Q']) ** 2)]
for q in Q: ok(q in t, 'NOT ON THE PAGE: ' + q)
print('check_walk: %d quotes, %d problems' % (len(Q), len(bad)), *bad, sep='\n  '); sys.exit(bool(bad))
