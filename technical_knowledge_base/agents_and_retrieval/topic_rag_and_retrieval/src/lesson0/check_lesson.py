"""Lesson 0's numbers and quotations against the runs: the counts said on the page (built index.html, Reading tab), the figures' data in parts/22_js_l0.js, wren's quoted answers, and that every id of the page before the course is still there.
usage: python3 -B src/lesson0/check_lesson.py   (standard library only; run after build.sh)"""
import json, os, re, sys
from html.parser import HTMLParser
H = os.path.dirname(os.path.abspath(__file__)); J = lambda p: json.load(open(os.path.join(H, p)))
class T(HTMLParser):
    def __init__(s): super().__init__(); s.d = 0; s.k = 0; s.o = []
    def handle_starttag(s, t, a):
        if t == 'div' and (s.d or dict(a).get('id') == 't-read'): s.d += 1
        s.k += t in ('script', 'style')
        if s.d and t in ('p', 'li', 'td', 'th', 'div', 'span', 'dd', 'pre', 'h2'): s.o.append(' ')
    def handle_endtag(s, t): s.k -= t in ('script', 'style'); s.d -= t == 'div' and s.d > 0
    def handle_data(s, x):
        if s.d and not s.k: s.o.append(x)
page = open(os.path.join(H, '../../index.html')).read(); t = T(); t.feed(page); txt = ' '.join(''.join(t.o).split()); bad = []
def say(*ps):
    for p in ps:
        if p not in txt: bad.append('not on the page: ' + p)
A = J('../world/numbers.json')['answers']['values']; B = A['by how']; P = A['paired on the 188']; L = J('out/l0.json'); S, V = L['scifact'], L['invented']; R = lambda h: B[h]['right of 188']
C = A['claims']; k0 = 'always "Supported" on the 188'; d = lambda k: P[k]['share right, difference']; pt = lambda x: f'{100 * x:.1f}'
X = J('out/more.json'); m = X['training claims, main set']; z = X['the 188 test claims (looked at after the fact)']; mc = m['passages against memory']['must choose']; I = '95% interval in points, drawing groups'; H2 = lambda o, h: o['by how'][h]; r1 = lambda v: f'{v:+.1f}' if v > 0 else f'{v:.1f}'
say(f"From memory wren is right on {R('memory')} of the {C['answerable']}, and with three passages on {R('bm25')}.", f"That is {R('bm25') - R('memory')} more", f"Add the baseline: {A[k0]}.", f"Now it gets {R('memory, forced')} from memory and {R('bm25, forced')} with passages", f"The gain from passages is now {R('bm25, forced') - R('memory, forced')}",
    f"Passages fixed {P['memory to bm25']['fixed']} claims and broke {P['memory to bm25']['broken']}")
sp = lambda o, h: (H2(o, h)['supported, right'], H2(o, h)['contradicted, right'])
(sa, ca), (sb, cb) = sp(z, 'memory, forced'), sp(z, 'bm25, forced'); say(f'passages bring wren {cb - ca} more contradicted claims and {sa - sb} fewer supported ones', f'from memory 141 {sa} {ca}', f'with passages 150 {sb} {cb}')
(sa, ca), (sb, cb) = sp(m, 'memory, forced'), sp(m, 'bm25, forced'); iv = lambda part, n: [round(v * n / 100) for v in mc[part][I]]
q1, q2, q3 = iv('all', m['claims']), iv('contradicted', m['contradicted']), iv('supported', m['supported'])
say(f"asked wren {m['claims']} fresh claims", f"Total {H2(m, 'memory, forced')['right']} {H2(m, 'bm25, forced')['right']} {mc['all']['claims gained']:+d} {q1[0]:+d} to {q1[1]:+d}", f"Contradicted ({m['contradicted']}) {ca} {cb} {cb - ca:+d} {q2[0]:+d} to {q2[1]:+d}", f"Supported ({m['supported']}) {sa} {sb} {sb - sa:+d} {q3[0]:+d} to {q3[1]:+d}")
say(*[f"{n} {r1(mc[p]['points'])} ({mc[p][I][0]} to {mc[p][I][1]})" for n, p in (('total', 'all'), ('contradicted', 'contradicted'), ('supported', 'supported'))])
fr = m['passages against memory']['may abstain']['all']; say(f"does rise, by {fr['points']} points ({fr[I][0]} to {fr[I][1]}); always \"Supported\" then gets {m['supported']},"); assert H2(m, 'bm25')['right'] == m['supported']
mid = lambda h: round(50 * (sp(m, h)[0] / m['supported'] + sp(m, h)[1] / m['contradicted'])); say(f"wren {mid('memory, forced')}% from memory and {mid('bm25, forced')}% with passages, a gain of {mc['mean of the two shares, points']} points ({mc['mean of the two shares, 95% interval, drawing groups'][0]} to {mc['mean of the two shares, 95% interval, drawing groups'][1]})")
a, b = d('memory to bm25'), d('memory, forced to bm25, forced'); F = P['memory, forced to bm25, forced']
say(f"the range {-round(188 * b['low'])} worse to {round(188 * b['high'])} better")
sd = X['must choose: how often "Contradicted", and right']; e1, e2 = (sd['main set, ' + h] for h in ('memory, forced', 'bm25, forced')); k = 'said Contradicted'; pq = lambda e: f"{100 * e['and right'] / e[k]:.0f}%"
say(f"{e1[k]} times from memory, and {e1['and right']} of these were right ({pq(e1)}). With passages it said it {e2[k]} times, and {e2['and right']} were right ({pq(e2)})"); rr = X['32 more at random']; a1, a2, a3 = rr['more'], rr['of these contradicted'], rr['called supported from memory']
say(f'it called {a3} claims supported, and {a2} of these are really', f'about {a1 * a2 / a3:.0f} would be right ({a1} × {a2} / {a3}). That makes {e1["and right"] + a1 * a2 / a3:.0f} right of {e2[k]}, or {rr["right in all, percent"]:.0f}%'); assert m['claims'] - e1[k] - a3 == 1; g0 = X['must choose, against always "Supported" (asked afterwards)']; say(f"by {g0['the 188, memory']['claims']} claims on the 188 and by {g0['main set, memory']['claims']} on the 320"); assert min(g0[i + ', memory'][I][0] for i in ('the 188', 'main set')) > 0
u = S['unable: memory on the 188, on the 112; BM25 on the 188, on the 112']; pc = lambda x, n: f'{100 * x / n:.0f}%'
ni = X['abstains']['three passages, no instruction']; ni = [ni['of the 188'], ni['of the 112']]; d2 = lambda x: round(100 * x[1] / 112) - round(100 * x[0] / 188)
say(f"From memory {pc(u[0], 188)} {pc(u[1], 112)} {R('memory')}", f"Passages {pc(ni[0], 188)} {pc(ni[1], 112)} {X['abstains']['three passages, no instruction']['right of 188']}", f"Passages and the instruction {pc(u[2], 188)} {pc(u[3], 112)} {R('bm25')}", f"on {pc(u[3], 112)} of the claims without evidence, instead of {pc(u[1], 112)}")
n = S['on the 188, verdicts, of them name a passage by number, of them a marked one']; say(f"wren gave {n[0]} verdicts with passages, and in {n[2]} of these")
f = S['found and right, found and not, missed and right, missed and not']; g = S['found, not right: unable or wrong']; m2 = S['missed: what wren said']; assert m2.get('wrong verdict', 0) == 0 and round(100 * f[0] / 167) == 71 and round(100 * f[2] / 21) == 33
mk = X['the 188 by a marked abstract']; say(f"right on {mk['missed']['memory']} of the 21 missed claims, and on {mk['found']['memory']} of the 167 found ones", f"{pc(f[2], 21)} right, against {pc(f[0], 167)}", f"the groups are {X['the 188 by evidence']['evidence in the prompt']['claims']} and {X['the 188 by evidence']['no evidence in the prompt']['claims']}")
say(f'Found: {f[0] + f[1]} claims.', f'right on {f[0]} of them (71%). On {g["unable"]} it says', f'Missed: {f[2] + f[3]} claims.', f'right on {f[2]} (33%), and says "Unable" on {m2["unable"]}', f'Of the {f[1] + f[3]} answers that are not right, {f[1]} came after a marked abstract was found, and {f[3]} after a miss', f"We ran it: {R('marked')}, against {R('bm25')}", f"leaves {188 - R('marked')} claims")
W = J('../world/out/answers.json')['where BM25 hurts wren']; bk = X['the 21 broken, by a marked abstract']; assert (bk['missed, unable'], bk['found, unable'], bk['found, wrong verdict']) == (9, 10, 2); say('of the 21, 19 became "Unable", 9 of them without a marked abstract; 2 became a wrong verdict)'); assert X['claims whose right answer turns round with the edited handbook'] == 40; assert W['count'] == 21
o = [V['open questions, ' + h] for h in ('memory', 'note', 'note missing')]
say(f"From memory {o[0].get('right', 0)} {o[0]['declines']} {o[0]['states something else']}", f"With three notes {o[1]['right']} 0 0", f"right on {V['note']['right']} of 40", f"abstains on all {V['memory']['unable']}", f"right on {V['note changed']['right']}, against {V['note']['right']} before")
assert V['open questions, memory, may decline']['declines'] == 20; say('Now wren declined all 20', 'wren is right on 39')
assert o[2]['declines'] == 18 and o[2]['states something else'] == 2 and V['note missing, forced']['said CONTRADICT'] == 40 and V['note missing, forced']['right'] == 20 and V['note']['the note in the prompt'] == 40
say(f"from {B['memory']['mean prompt tokens']:.0f} tokens to {int(B['bm25']['mean prompt tokens'] + .5):,}")
Q = {q['note']: q['answers'] for q in J('out/invented.json')['questions']}; sh = S['self-harm (claim 1270) on the full library, word for word']; q = lambda s: s.replace('"', "'")
flat = q(txt); [bad.append('quotation: ' + x) for x in (Q['pump']['memory']['answer'], Q['pump']['note']['answer'], Q['travel']['note missing']['answer'], sh['memory, forced']['answer'], sh['bm25']['answer']) if q(x) not in flat]
js = open(os.path.join(H, '../parts/22_js_l0.js')).read(); num = lambda s: [int(x) for x in re.findall(r"',(\d+),'", s)]
if [int(x) for x in re.findall(r',(\d+),(\d+)\]', js[js.index('BAR='):js.index('SAY=')]) for x in x] != [124, 0, *sp(z, 'memory, forced'), *sp(z, 'bm25, forced')]: bad.append('BAR split')
if num(js[js.index('BAR='):js.index('SAY=')]) != [R('memory'), R('bm25'), A[k0], R('memory, forced'), R('bm25, forced')]: bad.append('BAR')
if [int(x) for x in re.findall(r"',(\d+),1(?:88|12)\]", js)] != u[:2] + ni + u[2:]: bad.append('UN')
if [int(x) for x in re.findall(r"\['(?:good|un|bad)',(\d+)\]", js)] != [f[0], g['unable'], g['wrong verdict'], f[2], m2['unable']]: bad.append('HALF')
# since 2026-12-24 the older tabs stand on the last page: an old address must exist here, or there and match the redirect in 99_js_tabs.js
last = open(os.path.join(H, '../../choosing_a_retrieval_design/index.html')).read(); MOVED = re.search(r"else if\(/(\^\([^/]+\))/", open(os.path.join(H, '../parts/99_js_tabs.js')).read())[1]
for i in open(os.path.join(H, 'old_ids.txt')).read().split():
    if f'id="{i}"' in page or i == 'rd-s8': continue   # rd-s8 (cards of the older child pages): sent to the course list
    if not re.match(MOVED, i) or f'id="{i}"' not in last: bad.append('an old address is gone: ' + i)
if '✓ marked' in txt or '@@' in page: bad.append('marked chip or an unfilled slot')
print('\n'.join(bad) or 'lesson 0 numbers ok'); sys.exit(bool(bad))
