"""Every number that the text of lesson 6 states, from the runs in out/ or by calculation.  python3 lesson6/check_numbers.py"""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); D = {n[:-5]: json.load(open(f'{H}/out/{n}')) for n in os.listdir(H + '/out')}; bad = 0
page = open(H + '/../../index.html').read(); a = page.index('id="t-read"'); t = html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', re.sub(r'<svg.*?</svg>', '', page[a:page.index('id="t-adv"', a)], flags=re.S)))).replace('\xa0', ' ')
def ok(name, c):
    global bad
    if not c: bad += 1; print('WRONG', name)
def says(*S):
    for s in S: ok('text: ' + s, s in t)
mod = lambda g, n: pow(g, n, 19)
# the toy
ok('agreement', (mod(10, 3), mod(10, 4), mod(6, 3), mod(12, 4)) == (12, 6, 7, 7)); ok('all 18', len({mod(10, n) for n in range(1, 19)}) == 18); ok('all pairs', all(mod(mod(10, a), b) == mod(mod(10, b), a) == mod(10, a * b) for a in range(1, 19) for b in range(1, 19)))
for x, y in ((100, 5), (50, 12), (120, 6), (36, 17), (102, 7), (144, 11), (132, 18), (216, 7), (25, 6), (289, 4), (1000, 12), (10 ** 12, 7)): ok(f'{x} mod 19', x % 19 == y)
ok('10^12', 10 ** 12 - 52_631_578_947 * 19 == 7); ok('11 tens', (mod(10, 1), mod(10, 2), mod(10, 4), mod(10, 8), 17 * 5 % 19, 9 * 10 % 19, mod(10, 11)) == (10, 5, 6, 17, 9, 14, 14) and f'{11:b}' == '1011' and f'{19:b}' == '10011'); ok('middle', (mod(10, 5), mod(3, 3), mod(12, 5), mod(3, 4), mod(6, 5)) == (3, 8, 8, 5, 5))
ok('service B', (mod(10, 8), mod(12, 8), mod(17, 3)) == (17, 11, 11)); ok('XOR', (87 ^ 7, 80 ^ 7, 111 ^ 7, 50 ^ 7, 53 ^ 4, 49 ^ 7) == (80, 87, 104, 53, 49, 54) and ''.join(chr(ord(c) ^ 7) for c in 'What') == 'Pofs')
ok('tag', ((50 * 25 + 48 * 5 + 9) % 257, (54 * 25 + 48 * 5 + 9) % 257, 1499 - 5 * 257, 1599 - 6 * 257) == (214, 57, 214, 57)); ok('78 digits', len(str(2 ** 256)) == 78)
# growth
W = D['work']['rows']; R = {r['bits']: r for r in W}; ok('16 times', round(R[24]['tries'] / R[20]['tries']) == 16 and R[24]['at_most'] - R[20]['at_most'] == 8); ours = R[24]['tries'] / R[24]['median'] * 1000; ok('35 million', round(ours / 1e6) == 35)
ok('18 million s', round(2 ** 64 / 1e12 / 1e6) == 18); ok('213 days', int(2 ** 64 / 1e12 / 86400) == 213); ok('10^19 years', 1e19 < 2 ** 128 / 1e12 / 31_557_600 < 1.2e19); ok('43 days', round(1024 / 24) == 43)
# the runs
T0 = D['second']['times']
L, C, F, S, Z, P = (D[k] for k in ('listen', 'change', 'fresh', 'second', 'sizes', 'visible'))
ok('open', L['open']['question_readable'] and L['open']['answer_readable'] and L['open']['name_readable']); ok('closed', not L['closed']['question_readable'] and not L['closed']['answer_readable'] and L['closed']['name_readable']); ok('with keys', any('What colour' in r.get('text', '') for r in L['records']) and any('is blue' in r.get('text', '') for r in L['records']))
q = next(r for r in L['records'] if r['dir'] == 'up' and 'text' in r); an = next(r for r in L['records'] if r['dir'] == 'down' and 'text' in r); ok('record', q['size'] == 210 == 5 + 188 + 1 + 16 and q['content'] == 188 and 210 * 8 == 1680); ok('answer', an['size'] == 251 and round(q['ms']) == 163 and round(an['ms']) == 564); says(f"answer at {round(an['ms'] + 40)} ms", f"question at {round(q['ms'] + 40)} ms"); ok('1,361', T0['remembered']['down'] - 295 + 4 == T0['at once']['down'] == 1361)
ok('hellos', [r['size'] for r in L['records'] if not r['closed'] and r['size'] > 6] == [1566, 1215]); ok('tickets at 163', all(round(r['ms']) == 163 for r in L['records'] if r['what'] == ['NewSessionTicket'])); ok('two', sum(r['what'] == ['NewSessionTicket'] for r in L['records']) == 2)
ok('flip', C['question']['changed'].startswith('record 3 up, 210 bytes: byte 20') and C['answer']['changed'].startswith('record 8 down, 251 bytes') and C['ServerHello']['code'] == 35 and C['nothing']['code'] == 0 and C['answer without TLS']['code'] == 0)
ok('fresh', [F[f'recording {i}, keys of visit {k}']['opened'] for i in (1, 2) for k in (1, 2)] == [10, 0, 0, 10] and F['recording 1, keys of visit 1']['closed'] == 10)
T = S['times']; ok('1,295', T['first visit']['down'] - T['remembered']['down'] == 1295); ok('303', T['remembered']['up'] - T['first visit']['up'] == 303); ok('3 ms', all(0 < T[k]['median'] - n * 80 < 3 for k, n in (('first visit', 3), ('remembered', 3), ('at once', 2)))); ok('credits', S['replay']['credits'] == [20, 40, 60, 80] and S['replay']['flight'] == 2017)
ok('sizes', (Z['both']['client_hello'], Z['both']['server_hello'], Z['curve alone']['client_hello'], Z['curve alone']['server_hello']) == (1561, 1210, 512, 122) and 'padding' in Z['curve alone']['client_extensions'] and 1184 + 32 == 1216 and 1088 + 32 == 1120 and Z['both']['client_shares'][0]['bytes'] == 1216)
down = lambda k: {(r['what'][0], i): r['size'] for i, r in enumerate(T[k]['records']) if r['dir'] == 'down'}; got = lambda k, w: [s for (x, _), s in down(k).items() if x == w]
ok('where the 1,295 went', got('first visit', 'Certificate')[0] + got('first visit', 'CertificateVerify')[0] == 1006 and len(got('first visit', 'NewSessionTicket')) == 2 and got('remembered', 'NewSessionTicket') == [295] and got('remembered', 'ServerHello')[0] - got('first visit', 'ServerHello')[0] == 6 and 1006 + 295 - 6 == 1295)
ok('604 ms', 200 + 200 + 4 * 50 == 600 and 0xcd == 12 * 16 + 13 == 205 and [round(r['ms']) for r in L['records'] if not r['closed'] and r['size'] > 6] == [81, 82]); ok('73 bytes', all(r['size'] - r['content'] == 22 and len(r['text']) - len(json.loads(r['text'].split('data: ')[1].split('\n')[0])['text']) == 51 for r in P['records'] if '"text"' in r.get('text', ''))); ok('padding', 1566 - 517 == 1049 and 1184 + 32 == 1216)
ok('pieces', [r['size'] - 73 for r in P['records'] if '"text"' in r.get('text', '')] == [3, 4, 3, 5, 1]); ok('name', P['name'] == 'chat.test' and P['addresses'] == ['198.51.100.7', '203.0.113.10'])
says('22 packets', '6,246 bytes', '2,017 recorded bytes', 'together 1,295', '1,006 bytes less', '200 + 200 + 4 × 50 = 600, measured 604', 'The sky is pink.', 'RECORD_LAYER_FAILURE', 'X25519MLKEM768', 'is 0110 1111', '1,024 hours')
print('numbers:', bad, 'wrong'); sys.exit(bool(bad))
