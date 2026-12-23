"""Works the lesson's numbers out again from l14.json, looks for each in the built Reading tab, and checks the corrections of the Advanced tab. Prints every miss.   python3 lesson14/check_numbers.py"""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l14.json')); P = open(H + '/../../index.html').read(); n = '{:,}'.format; bad = 0
R = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', P[P.index('id="t-read"'):P.index('id="t-adv"')]))); ADV = P[P.index('id="t-adv"'):P.index('id="t-lab"')]


def ok(what, cond, *texts):
    global bad
    for t in texts:
        if not re.search(r'(?<![\d,.])' + re.escape(t) + r'(?![\d]|,\d)', R): bad += 1; print('NOT IN THE TEXT', what, t)
    if not cond: bad += 1; print('WRONG', what)


C = D['columns']; S, T = C['sender'], C['tokens']; tab = 1294901248; tail = 262144; mb = lambda v: f'{v / 1e6:,.1f}'; pg = D['pg']
ok('table', D['pg']['table']['bytes'] == tab == 158069 * 8192, '1,294,901,248', '158,069'); read = D['puzzle']['bytes']
ok('puzzle', read == tail + S['compressed'] + T['compressed'] == 14960275 and round(tab / read) == 87, n(read), n(S['compressed']), '87')
for r in pg['puzzle rows']: ok('answer', True, n(r[2]))
ok('columns', True, *(mb(c[k]) for c in C.values() for k in ('plain', 'encoded', 'compressed')))
su = {k: sum(c[k] for c in C.values()) for k in ('plain', 'encoded', 'compressed')}; ok('sums', su['compressed'] == 181340512, *(mb(v) for v in su.values()), f"{su['plain'] / su['compressed']:.1f}")
for k, c in C.items(): r = c['plain'] / c['compressed']; ok('smaller by ' + k, True, f'{r:.0f}' if r > 20 else f'{r:.1f}', f"{c['compressed'] / c['plain'] * 100:.1f}%")
two = S['plain'] + T['plain']; ok('steps', (mb(two), mb(tab - two), mb(two - read + tail), mb(read - tail), mb(tail), mb(read)) == ('145.6', '1,149.3', '130.9', '14.7', '0.3', '15.0') and round(tab / two) == 9 and round(two / (read - tail)) == 10, '1,149.3', '130.9', '145.6')
ok('file', su['compressed'] + 77754 + 2832799 + 12 == 184251077, '77,754', '184,251,077'); ok('groups', 81 * 122880 + 46720 == 10 ** 7 and 82 * 7 == 574 and len(D['groups']) == 82, '46,720')
ok('11 bits', 1024 < 1367 and 1423 < 2048 < 2243 and 10 ** 7 * 11 / 8 == 13.75e6 and D['round 1']['different in a full block, tokens'] == [1367, 1423], '1,367', '1,423'); ok('NULL', C['reply_to']['plain'] == 4 * (10 ** 7 - 970426))
g = D['groups'][40]; ok('group 40', (g['from'], g['to']) == ('2025-08-29 16:22:25', '2025-09-03 03:22:55') and g['sizes'][5:] == [165326, 329578] and 165326 + 329578 == 494904 and 494904 + tail == 757048 == D['day']['bytes'], '494,904', '757,048', '27,221', '4,893,447')
ok('by id', D['by id']['bytes'] == tail + 2221203 == tail + sum(g['sizes']) == 2483347 and round(2483347 / 32768) == 76, '2,483,347', '32,768'); ok('star', D['star'][0] == tail + su['compressed'] == 181602656 and round(181602656 / read) == 12, '181,602,656')
ok('shuffled', D['order']['day, shuffled' if isinstance(D['order']['day, shuffled'], int) else 'shuffled bytes'] is not None and '76815949' in json.dumps(D['order']) and '240386514' in json.dumps(D['order']), '76,815,949'); ok('sorted', '5388' in json.dumps(D['sorted by sender']), '5,388')
ok('vectors', -(-10 ** 7 // 2048) == 4883 and '4883' in json.dumps(D['vectors']), '4,883', '4,882.8'); ok('models', 158069 + 8129 + 1 == 166199 == pg['models']['pages'] and round(166199 * 8192 / 1e9, 2) == 1.36, '166,199', '8,129'); ok('export', D['export']['parquet'] == 435774 and D['export']['csv'] == 3320024, '435,774', '3,320,024')
ok('change', '184248346' in json.dumps(D['change one']), '184,248,346'); ok('first steps', all(v in json.dumps(pg) for v in ('38329', '38537')) and pg['index on sender']['price of a jump 1.1']['pages'] == 38329 and '38,329' in ADV and '181,340,512' in ADV, '856'); ok('small', 6 + 5 + 14 + 4 + 12 == 41 and 6 + 18 + 5 + 18 == 47 and 14 + 4 + 12 == 30 and 47 + 30 == 77 == 41 + 36)
q = list(D['condition'].values()); ok('condition', q == [757048, 757048, 28006105]); ms, dk = pg['ms'], D['duckdb ms']; ok('times', round(ms['one process'] / 1e3, 1) == .8 and all(12 <= a / b <= 20.05 for a, b in ((ms['one process'], dk['puzzle']['1']), (ms['2 more workers'], dk['puzzle']['3']), (ms['models, one process'], dk['models']['1']), (ms['models, 2 more workers'], dk['models']['3']), (.8, .04))) and round(260 / 4.3) == 60, '4.3 ms', '260 ms')
N = D['round 1']; h = [x for t in ('1 thread', '4 threads') for x in D['http']['puzzle'][t]]; by = [x['bytes'] for x in h]; rq = [x['requests'] for x in h]
ok('HTTP', (round(min(by) / 1e6), round(max(by) / 1e6), min(rq), max(rq), len(h)) == (33, 77, 87, 142, 15) and all(x == {'requests': 165, 'bytes': read, 'joined pieces': 0} for x in D['http']['puzzle']['1 thread, gap 0']) and all(x['bytes'] == 757048 for x in D['http']['day']) and N['gap, local file'] == {'0': [165, read], '1000000': [83, 80514996]}, '33 to 77 MB', '87 to 142', '80.5 MB')
ok('sum of sender', 5121952 * 13 == 66585376 and 4878048 * 8 == 39024384 and 66585376 + 39024384 == S['plain'] and 9989673 * 4 == T['plain'], '66,585,376', '39,024,384', '105,609,760', '39,958,692', '10,327'); ok('by hand', 5 * 8 + 3 * 13 == 79 and 8 + 13 + 1 == 22, '79 bytes', '22 bytes')
ok('other files', [round(N[a]['file'] / 1e6) for a in ('dictionary limit raised', 'version 2', 'sorted by sender')] == [271, 141, 161] and N['version 2']['id'][1] == 4170 and mb(N['dictionary limit raised']['body'][1]) == '43.7' and mb(N['version 2']['sent_at'][1]) == '8.4' and abs(N['as printed']['file'] - 184251077) < 3000 and N['dictionary with 24576 values'] and not N['dictionary with 24577 values'] and D['sorted by sender']['day opens'] == 3, '4,170', '24,576')
ok('as a text', 262144 + C['sent_at']['compressed'] + N['as a text']['tokens'] == N['as a text']['all'] == 28006105 and len(N['as a text']['tokens of row groups']) == 5 and '>=' in N['plan of the cast'] and N['pg']['one day']['the cast'] == N['pg']['one day']['messages'])
o = D['orders']; t, b, x = o['by time'], o['by sender'], o['shuffled']; ok('orders', [mb(v) for v in (t['columns']['body'], b['columns']['body'], b['one day'][1], b['users'][1], t['users'][1], x['columns']['sent_at'], *(x['columns'][c] - t['columns'][c] for c in ('chat_id', 'id', 'reply_to')), t['lookup tables'] - x['lookup tables'])] == ['65.6', '45.7', '1.9', '5.5', '15.0', '63.2', '10.4', '6.5', '5.7', '2.7'] and o['different texts']['assistant'] == 404 and b['body: row groups with a dictionary'] == 41 and round((10 ** 7 - 4878048) / 1e6, 1) == 5.1, '5.1 million', '404 different', '10.4 MB')
ok('version 2', [mb(abs(N['version 2'][c][1] - N['as printed'][c][1])) for c in ('reply_to', 'body')] == ['4.6', '7.1']); ok('copy in pages', round(757048 / 8192) == 92 and round(read / 8192) == 1826 and [round(pg[k]['size']['bytes'] / 1e6) for k in ('index on sent_at', 'index on sender')] == [315, 316], '1,826', '316 MB')
u = N['pg']; f5 = u['message 5,000,000: first change after a checkpoint, then again']; ok('log', f5[0] == 35648 and (min(f5[1:]), max(f5[1:])) == (112, 168) and [int(u[a]['median']) for a in u if a.startswith('5,000')] == [15928, 176] and u['summary table'] == {'rows': 856, 'pages as made': 8}, '15,928')
for c in ('puzzle', 'footer', 'log', 'pandas', 'models'):
    if html.escape(D['code'][c], quote=False).strip() not in P: bad += 1; print('output of', c)
for t in ('only as long as it keeps a snapshot', 'stores the first key of each block of 8,192 rows', 'Its numbers are from other data', *('This was section %d.' % i for i in (1, 2, 3, 4, 5, 6, 7, 11))):
    if t not in ADV: bad += 1; print('ADVANCED, missing:', t)
for t in ('id="s-ml"', 'id="s-ml-b"'):
    if ADV.count(t) != 1: bad += 1; print('ID', t)
print('numbers: problems', bad); sys.exit(bad > 0)
