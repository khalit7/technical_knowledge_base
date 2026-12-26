"""The numbers written in the text against the recorded runs (out/*.json) and plain arithmetic.  python3 lesson1/check_numbers.py"""
import json, os, re, html, ipaddress as ip
H = os.path.dirname(os.path.realpath(__file__)); D = lambda n: json.load(open(f'{H}/out/{n}.json'))
t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<(script|style)\b.*?</\1>', ' ', open(H + '/../../index.html').read(), flags=re.S)))); bad = []
def ok(name, cond, *phrases):
    miss = [p for p in phrases if p not in t]; print('ok  ' if cond and not miss else 'BAD ', name, *miss); (cond and not miss) or bad.append(name)
p = D('puzzle'); ok('both laptops have the same address, two outside', all('192.168.1.20/24' in p['address ' + c] for c in ('laptop', 'ben')) and [r['src'] for r in p['front'] if r['what'] == 'echo request'] == ['198.51.100.7', '198.51.100.8'], '198.51.100.8')
ok('80 ms for both', all(round(p[c][1]['t']) == 80 and p[c][1]['dst'] == '192.168.1.20' for c in ('laptop', 'ben')), 'yes, after 80 ms')
l = D('label'); q = l['question of 4000']; ok('three packets', [(r['bytes'], r['data']) for r in q] == [(1500, 1448), (1500, 1448), (1355, 1303)] and sum(r['data'] for r in q) == 4199 == 4000 + 199, '1,448 + 1,448 + 1,303 = 4,199', '199 bytes of its own')
b = bytes.fromhex(l['bytes']); ok('the label', len(b) == 84 == b[2] * 256 + b[3] and b[8] == 64 and b[9] == 1 and b[12:16] == bytes([192, 168, 1, 20]) and b[16:20] == bytes([203, 0, 113, 10]) and l['checksum over the 20 bytes, ffff when right'] == '0xffff', b[:20].hex(' '))
ok('10,000 bytes', 6 * 1448 == 8688 and 10000 - 8688 == 1312, '8,688', '1,312')
c = D('circle'); s = c['seen on the line']; ok('the circle: 63 crossings', [h for _, h in s] in (list(range(62, 0, -1)), list(range(63, 0, -1))) and 63 * 40 == 2520 and round(c['at the laptop'][1]['t'], -1) == 2560, '63 × 40 ms = 2,520 ms')
n = D('no_promise'); ok('ten pings', n['order'] == [1, 2, 3, 5, 4, 4, 7, 8, 9, 10] and sum(w == 'echo reply' for _, w in n['at_the_server']) == 10 and sum(w == 'echo request' for _, w in n['at_the_server']) == 10, '1, 2, 3, 5, 4, 4, 7, 8, 9, 10')
v = D('seeing'); ok('ttl 62 and 80.1 ms', v['ping'].count('ttl=62') == 5 and v['ping'].count('time=80.1') == 5, '64 − 62 = 2'); ok('one report of nine missing', v['trace three'].count('*') == 1, 'one of the nine'); ok('-I reaches the silent server', '3  203.0.113.10' in v['silent server, -I'], 'reached it at once')
a = D('translation'); ok('the phone gets another number', a['phone'][-1]['number'] == 7 and a['laptop'][-1]['number'] == 7 and a['front'][2]['number'] != 7, str(a['front'][2]['number']))
r = D('routine'); ok('the routine', 'default' not in r['computer'][0] and 'Network is unreachable' in r['computer'][2] and 'Host Unreachable' in r['router'][1] and '!H' in r['router'][2] and re.search(r'1  192.168.1.1  0.019 ms !N', r['line down'][2]) and r['further'][2].count('*') == 3 and '3  203.0.113.10' in r['whole'][2], 'only the home router, with !N')
for x, k in (('10.0.0.0/8', '16,777,216'), ('172.16.0.0/12', '1,048,576'), ('192.168.0.0/16', '65,536')): ok('size of ' + x, f'{ip.ip_network(x).num_addresses:,}' == k and str(ip.ip_network(x)[-1]) in t, k)
ok('/26', ip.ip_address('192.168.1.77') in ip.ip_network('192.168.1.64/26') and format(20, '08b') == '00010100' and format(77, '08b') == '01001101', '00010100', '01001101')
ok('IPv6', str(ip.ip_address('2001:db8:0:0:8:800:200c:417a')) == '2001:db8::8:800:200c:417a' and len(str(2 ** 128)) == 39, '39 digits')
print('problems', len(bad)); raise SystemExit(bool(bad))
