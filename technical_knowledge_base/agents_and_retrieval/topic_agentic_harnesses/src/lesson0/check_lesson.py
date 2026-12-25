"""Lesson 0's numbers and quotations against the runs: the counts said on the page (built index.html, Reading tab), and that every id of the page before the course is still there.
usage: python3 -B src/lesson0/check_lesson.py   (standard library only; run after build.sh; count.py and loop.py make the files in out/)"""
import json, os, re, sys
from html.parser import HTMLParser
H = os.path.dirname(os.path.abspath(__file__)); J = lambda p: json.load(open(os.path.join(H, p)))
class T(HTMLParser):
    def __init__(s): super().__init__(); s.d = 0; s.k = 0; s.o = []
    def handle_starttag(s, t, a):
        if t == 'div' and (s.d or dict(a).get('id') == 't-read'): s.d += 1
        s.k += t in ('script', 'style')
        if s.d and t in ('p', 'li', 'td', 'th', 'div', 'span', 'dd', 'pre', 'h2', 'h3', 'b'): s.o.append(' ')
    def handle_endtag(s, t): s.k -= t in ('script', 'style'); s.d -= t == 'div' and s.d > 0; s.o.append(' ' if t in ('td', 'th', 'pre') else '')
    def handle_data(s, x):
        if s.d and not s.k: s.o.append(x)
page = open(os.path.join(H, '../../index.html')).read(); t = T(); t.feed(page); txt = re.sub(r' ([.,:;)])', r'\1', ' '.join(''.join(t.o).split())); bad = []
def say(*ps):
    for p in ps:
        if re.sub(r' ([.,:;)])', r'\1', ' '.join(p.split())) not in txt: bad.append('not on the page: ' + p)
N = J('../world/numbers.json'); B = N['baselines']; O = J('out/l0.json'); P, C1, L = B['paste_small'], B['one_small'], B['loop_small']; pc = lambda x: f'{100 * x:.0f}%'; k = lambda x: f'{int(x):,}'
pr = {(x['a'], x['b']): x for x in N['compared']['pairs']}; g = pr['loop_small', 'paste_small'];
for r in (P, C1, L): assert r['of'] == 230
say(f"No tools {P['passed']} ({pc(P['success'])}) {k(P['median_tokens_in'])} {k(P['median_tokens_out'])} {P['median_seconds']:.1f}", f"One call {C1['passed']} The loop", f"The loop {L['passed']} ({pc(L['success'])}) {k(L['median_tokens_in'])} {k(L['median_tokens_out'])} 28.9"); assert abs(L['median_seconds'] - 28.85) < .001
whole = lambda v: round(100 * round(230 * v) / 230)   # every share is a whole number of 230 tries: round once, from the count
d = 100 * (L['passed'] - P['passed']) / 230; lo, hi = (whole(v) for v in g['range']); assert (round(d), lo, hi) == (33, 23, 44)
more = L['passed'] - P['passed']; say(f'solves {more} more of the 230 tries: 33 points', f'between {lo} and {hi} points', f"{L['passed']} of 230 tries solved instead of {P['passed']}: {more} more, or 33 points (range {lo} to {hi})", f"from {P['passed']} to {L['passed']} solved tries of 230", f"solves {L['passed']} tries and not {P['passed']}", f"{230 - L['passed']} of 230 tries were still not solved")
assert 9.5 < L['median_tokens_in'] / P['median_tokens_in'] < 10.5 and 4.5 < L['median_seconds'] / P['median_seconds'] < 5.5
e = P['ended']; u = e['patch did not fit'] + e['no patch']; say(f'In {u} of its 230 replies', f"all {u + e['cut off']} had been right. Then it would have {P['passed'] + u + e['cut off']} of 230, or {pc((P['passed'] + u + e['cut off']) / 230)}", f"Of the {e['finished']} replies that could be used, {P['passed']} were right", f"Another {e['cut off']} replies")
cg = pr['loop_coder', 'paste_coder']; say(f"solves {pc(77 / 230)} without tools and {pc(97 / 230)} with the loop: 9 points more, range 1 to 17"); assert (B['paste_coder']['passed'], B['loop_coder']['passed']) == (77, 97) and [whole(v) for v in (cg['difference'], *cg['range'])] == [9, 1, 17]
assert B['loop_small2']['passed'] == 0 and O['one call: the call'] == {'read_file': 230}
tt = N['tiny task']; ti = tt['tokens in']; dt = tt['tool descriptions']; assert tt['standing text'] + dt + tt['task'] == ti[0]; say(f"read {ti[0]} tokens for its first reply: {tt['standing text']} of standing text, {dt} of tool descriptions and {tt['task']} of the task", f'Then it read {ti[1]:,}, then {ti[2]:,}, then {ti[3]:,}: each time', f'Together that is {sum(ti):,} tokens read, to write {sum(tt["tokens out"])}', f"In finch it is {N['finch']['window']:,} tokens"); 
f5 = O['the tiny task with the loop, five runs']; assert f5['solved'] == 5 and f5['calls'][0] == 3 and f5['seconds'][0] == 3.3
z = O['no tools, tiny task']['replies']; assert [x['passed'] for x in z] == [True] * 4 + [False] and z[4]['prints for 5 and 350 cents'] == '0.00 3.00'; say('printed as 0.00, and 3.50 as 3.00')
R = O['a tool that does not exist']; assert R['passed']; say(f"After {R['calls']} tool calls the task (a basket that is empty but does not say so) was solved", R['answer'])
s = N['sandbox']; say(f"After {N['finch']['most tool calls']} tool calls it stops the model. A command may run for {s['seconds']} seconds"); pj = N['project']; say(f"{pj['files']} files of Python, {pj['lines of code']} lines of code", f"The {pj['visible tests']} tests that came with kiosk"); assert N['tasks']['test'] == 46
c = O['the thirteen tasks, in all']; assert c['claude'] == 13 and c['never solved by small'] == 7; say(f"with {c['claude calls'][0]} to {c['claude calls'][1]} tool calls each. finch, with its small model, solved {c['small']} of its {c['of']} tries at these 13 tasks, and never solved seven")
fin = L['ended']['finished']; w = L['said_finished_but_wrong']; E = O['ends']; row = lambda n, x: f"{n} {x['solved'] + x['not solved']} {x['solved']} {x['not solved']}"; say(row('The model stopped by itself', E['finished']), row('Stopped after 30 tool calls', E['too many calls']), row('The window was full', E['window full']), row('One reply became too long', E['cut off']), f"All 230 {L['passed']} {230 - L['passed']}", f'For {w} of these {fin} tries', f'{w} of the {fin} tries that the model ended'); assert sum(x['solved'] for x in E.values()) == L['passed'] and sum(sum(x.values()) for x in E.values()) == 230 and E['finished'] == {'solved': fin - w, 'not solved': w}; h = N['habits']['loop_small']
say(f"{h['runs stopped by the call limit']} of 230 tries reached 30 tool calls", f"{h['runs that ask for a tool that does not exist']} of 230 tries, at least once", f"{O['edits']['refused']} of {O['edits']['all']} changes were refused", f"{sum(E['window full'].values())} of 230 tries", f"{len(O['tests']['alter an existing test, unasked'])} of 230 tries altered one of kiosk's tests, unasked", f"{pc(O['cache share of the loop tokens'])} of the tokens read came from there")
D = O['done, and wrong: lost-cent, run 4']; assert D['visible tests pass'] and not D['passed']; say(D['reply'], "1, 1 and 1 34, 33, 33 34, 33, 33", "1, 2 and 4 15, 28, 57 14, 29, 57")
ex = [100 * w / 7 for w in (1, 2, 4)]; dn = [int(x) for x in ex]; lost = [x - y for x, y in zip(ex, dn)]; assert sum(dn) == 99 and lost.index(max(lost)) == 1; say(f"that is {ex[0]:.2f}, {ex[1]:.2f} and {ex[2]:.2f}. Rounded down it is {dn[0]}, {dn[1]} and {dn[2]}, together 99", f"lost most ({lost[1]:.2f})")
say(f"the shares are {100 * P['passed'] / 230:.2f}% and {100 * L['passed'] / 230:.2f}%"); tr = J('../world/out/tiny.json')['replies']; assert all(tr[i + 1]['tokens_in'] - tr[i]['tokens_in'] - tr[i]['tokens_out'] - sum(c['result_tokens'] for c in tr[i]['calls']) == 8 for i in range(3)); say('with 8 tokens of marks')
q = O['always solved by one reply']; assert len(q['tasks']) == 3; say(f"in {q['loop solved']} of {q['of']} tries", f"({q['tokens in, loop']:,} against {q['tokens in, one reply']:,} in the middle try of these three)"); assert abs(q['tokens in, loop'] / q['tokens in, one reply'] - 6.5) < .06
say(O['claude, tiny task']['reply']); assert J('out/loop.json')['same as recorded']
for i in open(os.path.join(H, 'old_ids.txt')).read().split():
    if f'id="{i}"' not in page: bad.append('an old address is gone: ' + i)
if '@@STATIC' in page or '@@loop' in page: bad.append('an unfilled slot')
print('\n'.join(bad) or 'lesson 0 numbers ok'); sys.exit(bool(bad))
