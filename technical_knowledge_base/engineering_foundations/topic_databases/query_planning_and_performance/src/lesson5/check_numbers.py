"""Works the lesson's numbers out again from l5.json, looks for each one in the built Reading tab, and checks that the corrections of the Advanced tab are in place. Prints every miss.   python3 lesson5/check_numbers.py"""
import html, json, os, re, statistics as st
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l5.json')); P = open(H + '/../../index.html').read(); S, B, A, J, X, V = (D[k] for k in ('stats', 'before', 'after', 'joins', 'export', 'evals'))
R = html.unescape(re.sub(r'<[^>]+>', ' ', P[P.index('id="t-read"'):P.index('id="t-adv"')])); ADV = P[P.index('id="t-adv"'):P.index('id="t-lab"')]; n = '{:,}'.format; bad = 0


def ok(what, cond, *texts):
    global bad
    for t in texts:
        if not re.search(r'(?<![\d,.])' + re.escape(t) + r'(?![\d]|,\d)', R): bad += 1; print('NOT IN THE TEXT', what, t)
    if not cond: bad += 1; print('WRONG', what)


pg = {a: b for a, b, _ in D['plan']['size']}; berlin, germany, ny, us = S['share of Berlin'], S['share of Germany'], S['share of New York'], S['share of the United States']; c = S['pairs']
ok('tables', sum(pg.values()) == 167375 == A['count']['pages'], '167,375', *(n(v) for v in pg.values())); ok('puzzle', B['count']['pages'] == 2441049 and 14.5 < 2441049 / 167375 < 15 and A['count']['spilled pages'] == 13906, '2,441,049', '13,906')
ok('scan', 1177 + 1000 + 250 == D['plan']['users in Berlin']['cost'], '2,427'); ok('Berlin', round(berlin * 30000) == 1090 and round(berlin * 1e5) == 3633 == c["city = 'Berlin'"]['estimate'], '1,090', '3,633', '3,632')
ok('Berlin and Germany', round(berlin * germany * 1e5) == 221 == c["city = 'Berlin' AND country = 'Germany'"]['estimate'] and round(3632 / 221) == 16, '221', '0.036333', '0.060733')
la = dict(S['cities: value, share'])['Los Angeles']; TWO = list(c)[-1]; ok('two cities', round((ny + la) * us * 1e5) == 14387 == c[TWO]['estimate'] and round(ny + la, 4) == .3591 and c[TWO]['true'] == 36034, '0.239267', '0.119833', '0.3591', '0.400633', '14,387', '36,034'); ok('33', round(10000420 / S['distinct values']['messages.chat_id']) == 33, '305,620', n(S['distinct chats in messages, true']))
for city, f in S['cities: value, share'][:6]: ok(city, True, f'{f:.5f}', n(round(f * 1e5)), n(dict(S['cities, true'])[city]))
h = (9 * 86400 - (7 * 86400 + 9 * 3600 + 58 * 60 + 49), (11 * 86400 + 4 * 3600 + 45 * 60 + 26) - (7 * 86400 + 9 * 3600 + 58 * 60 + 49)); ok('histogram', h == (136871, 326797) and round((10 + h[0] / h[1]) * 1e4) - 1 == 104187 == S['chats before 9 April 2025']['estimate'], '104,187', '104,188', '106,230', '0.4188')
ok('repair', True, *(n(A['pairs'][k]['estimate']) for k in list(A['pairs'])[2:] if 'New York\' AND' not in k), str(A['control: ANALYZE alone']['pairs']["city = 'Berlin' AND country = 'Germany'"]['estimate']), n(D['kinds']['mcv']["city = 'Berlin' AND country = 'Germany'"])); ok('autovacuum fills it', D['kinds']['autovacuum, before'] == 0 and D['kinds']['autovacuum, after'] == 1); ok('new sample', round(1064 / 30000 * 1e5) == 3547, '1,064')
for k, r in J['users with id <= k'].items(): ok('join, ' + k, r['chosen']['nodes'][0] == ('Nested Loop' if int(k) <= 100 else 'Hash Join'), n(r['nested loop']['pages']), n(r['hash join']['pages']))
m = J['messages per chat']; ok('merge', 'Merge Join' in m['chosen']['nodes'], n(round(m['chosen']['cost'])), n(m['chosen']['pages']), n(round(m['hash join']['cost'])), n(m['hash join']['pages']), n(m['hash join']['spilled pages']))
ok('pages of the loop', 1177 + 8129 + 358315 * 3 + 1356798 == 2441049 and round(1356798 / 358315, 1) == 3.8 and round(358315 * 5.11 / 1e6, 2) == 1.83, '358,315')
# the two prices, from the printed parts and the price list
def parts(o, chats, base, plan):
    """find the chats; read messages; the dict; spill (the rest, and it must be the price of writing and reading the pages of both sides)"""
    msgs, tested, found = 283074.25, 5108215, o['nested loop, from its parts']['rows']; d = chats * .0125 + tested * .00375 + found * .0125; return base, msgs, d, o['hash join']['cost'] - base - msgs - d
for o, chats, users in ((B, 143870, 14387), (A, 364500, 36450)):
    q = o['nested loop, from its parts']; h = parts(o, chats, q['price of the chats'], o['plan']); ok('chats', users * 10 == chats == q['chats'], n(users), n(chats))
    ok('nested loop', abs(q['price of the chats'] + chats * 1.9546 - q['cost']) < 3, n(round(round(q['price of the chats']) + chats * 1.9546)), n(round(q['price of the chats'])))
    ok('hash join', abs(h[3] - (0 if o is B else 42756)) < 1 and sum(round(x) for x in h) == round(o['hash join']['cost']), *(n(round(x)) for x in h[:3]), n(round(o['hash join']['cost'])))
ok('17 and 5.1', round(33 * 5108215 / 10000420) == 17 and round(10.00042 * 5108215 / 10000420, 1) == 5.1 and round(5108215 / 10000420 * 100) == 51 and 'cost=2856.84..23610.95 rows=143870' in B['plan'] and 'rows=734919' in B['plan']); ok('spill', abs(1424 + 1424 + 2 * 19954 - 42756) < 2, '42,756'); ok('one chat', abs(1.7718 + .17 + .0128 - 1.9546) < 1e-9 and 'cost=0.43..1.77 rows=17' in B['plan'], '1.9546')
X2 = D['right']; ok('both right', 'Hash Join' == X2['count']['nodes'][1] and 'Nested Loop' == X2['New York alone']['count']['nodes'][1] and X2['New York alone']['count']['pages'] == 1605436, n(int(round(X2['nested loop, from its parts']['cost'], -3))), n(round(X2['hash join']['cost'])), *(n(round(X2['New York alone'][k]['cost'])) for k in ('nested loop, from its parts', 'hash join')), '1,605,436')
Q = D['curve']['points']; up = [(a, b) for a, b in zip(Q, Q[1:]) if b[1] - a[1] > 20000]; ok('one step', len(up) == 1 and 150000 < up[0][0][0] < up[0][1][0] < 155000 and 40000 < up[0][1][1] - up[0][0][1] < 42000 and sum(q[0] < 370000 for q in Q) == 22, '150,000')
drawn = json.loads(re.search(r'"curve":(\[\[.*?\]\])', P)[1]); at = lambda x: next(a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(drawn, drawn[1:]) if a[0] <= x <= b[0]); ok('curve through the two prices', abs(at(143870) - 336826) < 30 and abs(at(364500) - 396703) < 60)
x = next(x for x in range(160000, 220000) if 23611 + (x - 143870) * .00125 + x * 1.9546 > at(x)); ok('crossing', abs(x - 183000) < 700, '183,000'); ok('merge join', '479172.29' in D['curve']['merge join only'][0], '479,172')
ok('parts of the hash join', 2 * 19954 == 39908 and 39908 + 2848 == 42756 and [round(143870 * .0125), round(5108215 * .00375), round(B['nested loop, from its parts']['rows'] * .0125), round(364500 * .0125), round(A['nested loop, from its parts']['rows'] * .0125)] == [1798, 19156, 9186, 4556, 23274])
g = D['curve']['per user']; big = D['curve']['most chats among the first 1,000 users'][0]; ok('one user with many chats', big == [778, 10099] and .45 < big[1] / g['1000']['chats'] < .55, '10,099'); ok('walks', 4778 + 4 * 150000 == V['no statistics']['count']['pages']); ok('chats repaired', round(23887 + 364500 * 1.3745) == 524892, '525,000')
def walk(loops, n=33, T=158069, I=11138, N=10000420):
    """one walk through messages_chat_id, repeated `loops` times: pages (Mackert and Lohman), the way down, entries and rows"""
    ml = lambda t, x: min(2 * t * x / (2 * t + x), t); return ml(T, n * loops) / loops * 4, ml(I, loops) / loops * 4, 24 * .0025 + 3 * .125, n * .0075 + n * .0125
ok('1.7718 is the price for a million walks', [round(v, 4) for v in walk(1e6)] == [.6323, .0446, .435, .66] and abs(sum(walk(1e6)) - 1.7718) < 5e-4 and round((158069 + 11138) * 4 / 1e6, 3) == .677 and round(.435 + .66, 3) == 1.095, '0.677', '1.095', '0.170', '0.013', '21,378', '11,138')
ok('walks, rounded', round(143870 * 1.9546) == 281208 and round(364500 * 1.9546) == 712452 and 23611 + 281208 == 304819 and 23887 + 712452 == 736339 and [round(v / 1000) for v in (B['count']['cost'], B['hash join']['cost'], 736339, A['hash join']['cost'])] == [305, 337, 736, 397], '281,208', '712,452', '305,000', '337,000', '736,000', '397,000')
z = D['curve']['crossing in section 6']; ok('a walk in section 6', all((a < b) == (u < 340) for u, a, b in z) and 58 < next(a / u for u, a, b in z if u > 340) < 63 and D['curve']['correlation of messages.chat_id'] > .99); ok('hits, cold', all('hit=2231906' in x['cold']['buffers'] for x in D['cold']['nested loop']) and [round(v / 1e6, 1) for v in (2231906, 2441049)] == [2.2, 2.4], '2.2', '2.4'); ok('merge times', [round(v / 1000, 1) for v in D['curve']['messages per chat, ms'].values()] == [.7, 2.4], '0.7 s', '2.4 s'); K = lambda v: round(v, -3); ok('the sums in the text', K(24000 + 144000 * 1.95) == 305000 and K(24000 + 365000 * 1.95) == 736000 and 24000 + 283000 + 30000 == 337000 and 24000 + 283000 + 47000 + 43000 == 397000 and [K(v) for v in (23611, 23887, 283074, 30141, 46986, 42756)] == [24000, 24000, 283000, 30000, 47000, 43000], '24,000', '1.95', '30,000', '47,000', '43,000')
Z = D['like']; ok('LIKE', round(Z['share of New York'] * Z['share of the United States'] * 1e5) == Z['estimate'] == 9471, '0.237667', '0.3985', '9,471'); e = Z['export: chats, top join']; ok('crossing of the export', 200000 < max(c for c, j in e if j == 'Nested Loop') < 220000)
t = D['New York alone, times (first draft, same script)']; ok('New York alone, times', [f"{t[k][s] / 1000:.1f}" for k in ('nested loop', 'hash join') for s in ('warm', 'cold')] == ['0.9', '3.4', '1.0', '1.2'], '0.9 s', '3.4 s')
ok('export, sort', round(554.592 - 478.334) == 76 and round(1e6 / S['distinct values']['chats.user_id']) == 20, '76 ms', '554.592'); ok('rounded chats', True, '144,000', '365,000', '358,000'); ok('merge pages', 45140 + 8129 == 53269 and 45140 + 10864 == 56004 and 34046 + 11094 == 45140, '45,140', '10,864'); ok('bitmap', '135.77' in D['plan']['24 messages, bitmap scan'], '135.77'); ok('rows on a page', 4778 * 113 == 539914 and round(750000 / 4778) == 157, '4,778')
for k, a, b in (('nested loop', '4.0 s', '1.4 s'), ('hash join', '1.2 s', '1.0 s')): ok('time ' + k, all(f"{st.median(x[s]['ms'] for x in D['cold'][k]) / 1000:.1f} s" == t for s, t in (('cold', a), ('warm', b))), a, b)
ok('export', 126363 + 211033 == X['count']['pages'] and 104398 + 179701 == 284099 and round(284099 / 337396 * 100) == 84 and round(.009 * 41883) == 377 and round(40568 * 1024 / 1e6, 1) == 41.5, '337,396', '284,099', '416,067', '41.5 MB', n(A['export']['count']['pages']))
ok('evals', round(V['no statistics']['all'] / 200) == V['no statistics']['one run of the table'] == 2700, '539,914', '2,700', '150,025', '604,778', '12,907'); ok('delete', V['inside: rows left'] == 600000 and V['after ROLLBACK'] == 750000, '600,000', '750,000')
for t in ('do not use a parallel plan', '2<sup>9</sup> = 512', 'That 100 is a floor', '4,000,000 / 13,815 = 290', 'but not a crash', 'any other update writes to every index', 'extended statistics (below) are not kept', 'execution 11', 'off by default in 19', 'pg_plan_advice', '71.0 ms', '0.056 ms', '1.42 ms against 0.22 ms', 'much the same in most', '400 settings', 'This was section 9', 'Disabled: true'):
    if t not in ADV: bad += 1; print('ADVANCED, missing:', t)
if 'postgresql.org/docs/current' in P: bad += 1; print('a link to /docs/current/')
if any('This was section %d.' % i not in ADV for i in range(1, 12)): bad += 1; print('section numbers')
# the lab's answers: every number of three digits or more stands in that exercise's recorded output, or is worked out here
LAB = open(H + '/../parts/52_js_lab.js').read(); KNOWN = {'stale': {999000, 1000, 901000}, 'limit': {969, 442768}, 'generic': {100000, 167375}, 'par': {2491039, 7473118}, 'subplan': {50000}, 'spill': {540, 342, 256}, 'lossy': {158757}}
for m in re.finditer(r"\{id:'(\w+)',nm:(.*?)(?=\n \{id:|\nlet cur)", LAB, re.S):
    have = {float(x) for x in re.findall(r'\d+(?:\.\d+)?', ' '.join(str(v) for v in D['lab'][m.group(1)].values()))} | KNOWN.get(m.group(1), set())
    for x in re.findall(r'\d[\d,]*\d\d(?:\.\d+)?', m.group(2)):
        if float(x.replace(',', '')) not in have: bad += 1; print('LAB', m.group(1), x)
print('misses:', bad)
