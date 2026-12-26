"""Every number and claim that the text of lesson 20 states by hand, from the runs in out/ or by calculation (fill.py asserts the rest while building).  python3 lesson20/check_numbers.py"""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); D = {n[:-5]: json.load(open(f'{H}/out/{n}')) for n in os.listdir(H + '/out')}; bad = 0
page = open(H + '/../../index.html', encoding='utf8').read(); a = page.index('id="t-read"'); t = html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', re.sub(r'<svg.*?</svg>', '', page[a:page.index('id="t-adv"', a)], flags=re.S))))
def ok(name, c):
    global bad
    if not c: bad += 1; print('WRONG', name)
def says(*S):
    for s in S: ok('text: ' + s, s in t)
C, J, N, B, R, K, W = (D[k] for k in ('count', 'jump', 'denied', 'box', 'replay', 'keygen', 'whole')); med = lambda k: C[k]['median']
ok('toy', pow(10, 9, 69) == 43 and pow(43, 5, 69) == 10 and pow(20, 9, 69) != 43); says('keeps only the remainder of 69: 43', 'the remainder of 69 is 10')
ok('sum', 10 * 80 + 120 == 920 and round(C['median out']) == 939); says(f"With {round(C['median out']) - 920} ms of calculation", f"939 + 80 + {C['median'] - 939 - 80} = {C['median']:,} ms from pressing Enter", f"calculation for both logins {med('through') - 1440 - 40 - 84}, look-up and start 80 + 4. Together {med('through'):,} ms", "nine trips were left", f"took {med('nodelay')} ms instead of {C['median']:,}", f"took {med('through'):,} ms, for two logins")
ok('trips', all(r['trips'] == 12 for r in C['runs'])); more = (med('through') - C['median']) / 80; ok('seven trips more', 6.6 < more < 7.6); ok('city', 110 < 12 * 5 + 40 + 19 < 125)
ok('box', len(B) == 32 == 4 * 4 * 2); says('All 32 combinations')
for k, v in B.items():
    h, m, g = k.split(); ok('box ' + k, (v['file'] == ['cluster', 'ana']) == (h == 'open') and (v['agent'] == ['cluster', 'ana']) == (g == 'on' and m in ('broken', 'false-first')) and (v['ana'][0] or v['ana'][1]) == {'genuine': 'jump', 'broken': 'jump', 'false-known': 'Host key verification failed.', 'false-first': 'middle'}[m])
ok('five', len(C['runs']) == 5); ok('two logins, one passphrase', K['agent']['out'].endswith('jump\njump')); ok('try', 95 <= sorted(K['ms per try'])[2] <= 105); ok('key size', W['key_bytes'] == 51 and '256 SHA256' in D['first']['owner'])
ok('from', J['from'].startswith('10.0.0.40')); ok('second refusal', all(x['client']['code'] == 255 for k, x in N.items() if k not in ('fine', 'refused', 'silent') and 'with IdentitiesOnly' not in k)); ok('no user', D['config']['no user']['err'].startswith('root@'))
ok('time', 1000 < W['plain']['ms'] < 1100); says('227 bytes long', '3,849 bytes in one direction, 3,797 in the other', 'After the sixth refusal')
print('wrong', bad); sys.exit(bad > 0)
