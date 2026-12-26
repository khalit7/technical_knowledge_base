"""The numbers written in the text against the recorded runs (out/*.json) and plain arithmetic.  python3 lesson2/check_numbers.py"""
import html, json, os, re, statistics as st
H = os.path.dirname(os.path.realpath(__file__)); D = lambda n: json.load(open(f'{H}/out/{n}.json'))
t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<(script|style)\b.*?</\1>', ' ', open(H + '/../../index.html').read(), flags=re.S)))); bad = []
def ok(name, cond, *phrases):
    miss = [p for p in phrases if p not in t]; print('ok  ' if cond and not miss else 'BAD ', name, *miss); (cond and not miss) or bad.append(name)
ms = lambda r: int(r['printed'].split()[0]); mid = lambda L: next(r for r in L if ms(r) == st.median(map(ms, L)))
p = D('puzzle'); g, l = mid(p['good']), mid(p['lost']); G = [round(r['t'], 1) for r in g['laptop']]
ok('the puzzle', len(p['good']) == len(p['lost']) == 5 and all(r['dropped'] == 1 for r in p['lost']) if 'dropped' in p['lost'][0] else True, f'{ms(g)} ms, 229 bytes', f'{ms(l)} ms, 229 bytes', f'did it cost {ms(l) - ms(g)} ms')
ok('question 137 bytes, answer 229', [r['data'] for r in g['laptop'] if r['data']] == [137, 229], 'bytes 1 to 137', '1 to 229')
ok('rows of the good run', len(G) == 10 and G[0] == 0, *(f'{x}' for x in G[1:]))
ok('by hand', 80 + 80 + 400 == 560 and 560 + 280 == 840 and 80 + 200 == 280 and 280 / 80 == 3.5, '560 ms', '840 ms', 'three and a half trips')
ok('bytes of three packets', 1448 * 2 == 2896 and 2897 + 1303 - 1 == 4199, '1,449 + 1,448 − 1 = 2,896', '2,897 + 1,303 − 1 = 4,199')
s = D('small_answers'); a = s['again and again']['sent']; w = [round(y - x) for x, y in zip(a, a[1:])]; ok('five losses in a row', all(1.9 < y / x < 2.1 for x, y in zip(w[1:], w[2:])), ', '.join(f'{x:,}' for x in w) + ' ms')
for k in ('confirmation', 'answer', 'hello'): ok(k + ' lost', len(s[k]) == 3, f'{ms(mid(s[k])):,} ms')
c = mid(s['confirmation']); ok('the copy is read once', sum(r['data'] == 137 for r in c['server']) == 2 and sum(r['data'] == 229 for r in c['server']) == 1, 'answered once')
f = D('five'); R = f['data 2']; ok('packet 2 lost: 1,000, then 4,000 after 84 ms', all([x[1] for x in r['reads']] == [1000, 4000] and r['reads'][1][0] - r['reads'][0][0] in (84, 85, 83) for r in R), 'nothing for 84 ms, then 4,000 at once')
r = D('reading'); ok('one read', 'received: 1019' in r['read_once.py long'] and 1024 - 5 == 1019 and 3073 + 5 == 3078, '3,073 bytes were announced and 1,019 were read')
o = D('often'); n = [sum('JSONDecodeError' in x for x in L) for L in o['read_big.py']]; ok('five sets of twenty', [len(L) for L in o['read_big.py']] == [20] * 5 and all('JSONDecodeError' in x for L in o['read_once.py'] for x in L) and sum(map(len, o['read_once.py'])) == 100 and all('3059 letters' in x for x in o['read_all.py'][0]) and len(o['read_all.py'][0]) == 20, f'between {min(n)} and {max(n)} of 20 failed', 'all 100 runs failed', 'All 20 runs with this program were complete')
R = D('longer'); ok('longer lines', all(0 <= x - min(r + max(200, 2 * r), 2 * r + 200) <= (10 if r < 200 else 66) for k, L in R.items() for r in [int(k.split()[1])] for x in L), '160 + 320 = 480 ms', '2 × 240 + 200 = 680 in place of 720', *(f'{st.median(L):.0f} ms' for k, L in R.items() if k != 'trip 240'))
U = D('unread'); ok('closing with unread bytes', 'ConnectionResetError' in U['server'] and any('RST' in r['flags'] for r in U['rows']) and not any('FIN' in r['flags'] for r in U['rows'] if r['frm'] == 'laptop'), 'still unread')
ok('asyncio, sockets made by hand', D('older_page')['asyncio: protocol, TCP_NODELAY'].split() == ['6', '1', '0', '0', '6', '1', '0', '0'], 'open_connection(sock=...)')
h = D('halves'); ok('close and shutdown', 'read 3000' in h['shutdown(socket.SHUT_WR)']['client'] and any('RST' in r['flags'] for r in h['close()']['rows']) and not any('RST' in r['flags'] for r in h['shutdown(socket.SHUT_WR)']['rows']) and 'BrokenPipeError' in h['server'], 'read all 3,000 bytes')
ok('a silent line', D('silence')['still waiting after 40 s'] is True, '40 seconds later it still waited'); q = D('same_port')['two ports allowed'].split('\n'); ok('one port, two destinations', q[0].split()[-1] == q[1].split()[-1] and 'Cannot assign' in q[4])
z = D('tokens'); ok('tokens', all(x['dropped'] == 1 and len(x['sent']) == 2 for L in z.values() for x in L), f"{st.median(x['waited'] for x in z['packet 3 lost']):.1f} ms after it left")
e = D('closing'); ok('TIME_WAIT', 60 <= e['gone after s'] < 65 and 60999 - 32768 + 1 == 28232, 'about 28,000 port numbers')
u = D('udp'); ok('UDP', 'piece 3' not in u['take'] and 'piece 4' in u['take'], 'UDP 8')
k = l; T = [float(x) for x in re.findall(r'00:00:0(\d\.\d+)', k['tcpdump'])]; w5 = [r['t'] for r in l['laptop'] if r['data'] == 137]; ok('section 5 and the recording are one run', abs((T[4] - T[3]) * 1000 - (w5[1] - w5[0])) < .5 and 'bytes_sent:274' in k['ss -tin'] and 'retrans:0/1' in k['ss -tin'], f'{w5[1] - w5[0]:.0f} ms later', 'two times 137')
print('problems', len(bad)); raise SystemExit(bool(bad))
