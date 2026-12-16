"""Check that the numbers the lesson (Reading tab) quotes are the ones fog_pg.json, reinforce_torch.out and the world's numbers.json hold.
Each expected string is built from the data and must appear in the Reading tab's text of ../index.html.
    python3 check_numbers.py        (exit 1 on a problem)
"""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(H, 'fog_pg.json')))
w = json.load(open(os.path.join(H, '..', '..', 'src', 'world', 'numbers.json')))
s = open(os.path.join(H, '..', 'index.html')).read()
s = s[s.index('id="t-read"'):s.index('id="t-adv"')]
s = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', s, flags=re.S)
text = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s)))
m = lambda x, k=2: ('%.*f' % (k, x)).replace('-', '−')
sg = lambda x, k=2: ('+' if x > 0 else '') + m(x, k)
torch_out = open(os.path.join(H, 'reinforce_torch.out')).read()
tl = dict(re.findall(r'(random policy|good policy)\s+average return\s+(-?[\d.]+)\s+average "loss"\s+(-?[\d.]+)', torch_out) and
          [(a, (b, c)) for a, b, c in re.findall(r'(random policy|good policy)\s+average return\s+(-?[\d.]+)\s+average "loss"\s+(-?[\d.]+)', torch_out)])
u, dd, ep, c, p, s6, br = d['uniform'], d['doors'], d['episode'], d['curves'], d['ppo'], w['stage6'], w['bridge']
want = [
    'worth −11.4 from either corner', 'is worth −17.18 (a1 −40.33, e1 5.97)'.replace('−17.18', m(d['eps_greedy']['J'])),
    'best is worth %s' % m(s6['best_deterministic']['value'], 0), 'largest, %s, at' % m(s6['best_stochastic']['value'], 0),
    '10 − 1/0.25 − 1/0.75 = 10 − 4 − 1.33 = %s' % m(dict((str(k), v) for k, v in [(x[0], x[1]) for x in d['scan']])['0.25']),
    '(%s, %s, 0)' % (sg(dd['grad'][0], 1), sg(dd['grad'][1], 1)), 'pays %s this time' % m(dd['sample']['reward']),
    '(%s, %s, %s)' % tuple(sg(x) for x in dd['sample']['est']),
    'falls from %s to %s' % (m(dd['var_b0']), m(dd['var_bJ'])),
    'is %s without a baseline and %s with' % (format(round(d['variance']['var_no_baseline']), ','), round(d['variance']['var_baseline'])),
    'The advantages are %s, %s, %s and %s' % tuple(sg(x, 1) if x > 0 else m(x, 0) if x == int(x) else m(x, 1) for x in u['A']['a1']),
    'δ = −1 + (−9.8) − (−11.4) = 0.6',
    'climbs from −11.4 to %s after 200 episodes, %s after 500 and %s after 2,000' % (m(c['reinforce']['J']['mean'][20]), m(c['reinforce']['J']['mean'][50]), m(c['reinforce']['J']['mean'][-1])),
    'in %d of 20 runs' % sum(x < 0.01 for x in c['reinforce_big']['final_minp']),
    'median run ends at %s' % m(c['reinforce_big']['J']['median'][-1]),
    '%s after 10 batches, %s after 150' % (m(p['one_epoch']['J']['median'][10]), m(p['one_epoch']['J']['median'][-1])),
    'median run ends at %s, the best deterministic' % m(p['ten_unclipped']['J']['median'][-1]),
    '%s after 10 batches, that is 160 episodes (one epoch: %s; the actor-critic of section 5 after 160 episodes: median 3.59 of 100 runs), and %s after 150, with %d run of the 20' % (m(p['ten_clipped']['J']['median'][10]), m(p['one_epoch']['J']['median'][10]), m(p['ten_clipped']['J']['median'][-1]), p['ten_clipped']['collapsed']),
    'all 20 runs collapse' if p['ten_unclipped']['collapsed'] == 20 else 'MISSING',
    'it is −90.14 for the random policy' .replace('−90.14', m(float(tl['random policy'][1]))),
    '%s for a good policy (average return %s' % (m(float(tl['good policy'][1])), m(float(tl['good policy'][0]))),
    '= −1, then −1 + (−9.8) − (−11.4) = 0.6, then −1 + (−4.2) − (−9.8) = 4.6, then 10 + 0 − (−4.2) = 14.2',
    '4.6 + 0.5 × 14.2 = %s' % m(ep['gae']['0.5'][2], 1),
    'gives it +%s, the return minus' % m(ep['gae']['1'][0], 1),
    'the group\'s standard deviation (%s, the population convention: divide by 4, not 3), giving %s, %s, %s and %s' % ((m(br['group']['std'], 3),) + tuple(sg(x, 3) for x in br['group']['advantages'])),
    'left goes from 0.25 to %s' % m(ep['probs_after_0.1'][1][2]), 'down rises to %s' % m(ep['probs_after_0.1'][2][1]),
    'left rises to %s, and so does the useless bump right, to %s' % (m(ep['probs_after_0.1'][3][2]), m(ep['probs_after_0.1'][3][3])),
    '(−0.6, −0.6, +0.6, +0.6)' if [round(x, 2) for x in d['variance']['exact_grad'][1]] == [-0.6, -0.6, 0.6, 0.6] else 'MISSING',
    'a factor of about %d' % round(2.718281828 ** p['ten_unclipped']['max_log_ratio_median'], -2),
    'a factor of about %s' % m(2.718281828 ** p['ten_clipped']['max_log_ratio_median'], 1),
    *['%s ± %s' % (m(c[k]['J']['mean'][e // 10]), m(c[k]['J']['se'][e // 10])) for k in ('reinforce', 'base', 'ac') for e in (200,)],
    '4.75 ± 0.17 and 4.58 ± 0.18'.replace('4.75 ± 0.17', '%s ± %s' % (m(c['reinforce']['J']['mean'][50]), m(c['reinforce']['J']['se'][50]))).replace('4.58 ± 0.18', '%s ± %s' % (m(c['base']['J']['mean'][50]), m(c['base']['J']['se'][50]))),
    'the actor-critic is at %s with none of its 100 runs stuck' % m(c['ac']['J']['mean'][-1]),
    'averages %s and with the baseline 5.35, %d runs of each stuck near −1.1' % (m(c['reinforce']['J']['mean'][-1]), sum(x < 0 for x in c['reinforce']['final_J'])),
    'has probability %s on average' % m(c['reinforce']['minp']['mean'][-1]),
    'reaches %s ± %s after 200 episodes' % (m(c['base_exact_start']['200']['mean']), m(c['base_exact_start']['200']['se'])),
    'median %s of 100 runs' % m(c['ac']['J']['median'][16]),
    'averaged %s of a possible 6 after 500 episodes' % m(c['reinforce']['J']['mean'][50]),
    'gets +%s at λ = 0.95 against +%s at λ = 1' % (m(ep['gae']['0.95'][0], 1), m(ep['gae']['1'][0], 1)),
]
bad = [x for x in want if x not in text]
for x in bad:
    print('NOT ON PAGE:', x)
print('check_numbers: %d numbers, %d problems' % (len(want), len(bad)))
sys.exit(1 if bad else 0)
