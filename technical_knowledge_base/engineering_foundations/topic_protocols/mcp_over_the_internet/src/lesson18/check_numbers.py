"""Recalculates what the lesson works out in words, from the runs and from the built page. python3 lesson18/check_numbers.py"""
import html, json, os, re, statistics
H = os.path.dirname(os.path.realpath(__file__)); O = lambda n: json.load(open(f'{H}/out/{n}.json')); page = open(H + '/../../index.html').read()
t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', page, flags=re.S)))); n = 0
def there(s):
    global n; n += 1; assert s in t, 'not on the page: ' + s
R = O('remote'); last = round(statistics.median(max(x['t'] for x in r['rows'] if x['data'] > 0) for r in R['runs'])); there('6 trips of 80 ms are 480 ms'); there(f'We measured {last}'); there(f'The other {last - 480} ms')
up = [x['t'] for x in R['runs'][0]['rows'] if x['frm'] == 'laptop' and x['data'] > 0]; assert sum(b - a > 60 for a, b in zip(up, up[1:])) == 4      # name, key, three questions: five moments at which the laptop sends data (the SYN carries none)
aaaa = [(lambda d: d[1] - d[0])([x['t'] for x in r['rows'] if x['proto'] == 'DNS' and x['frm'] == 'resolver']) for r in R['runs']]; assert all(15 < a < 30 for a in aaaa)
c = O('copies'); assert c['legacy 5']['ok'] == 0 and c['2026-07-28 5']['ok'] == 20; there('five copies that got the requests in turn answered 0 of 20 calls; without it 20 of 20'); logs = [l.split('|')[3][-4:] for l in c['legacy 5']['first']]; assert logs == ['8001', '8002', '8003', '8004', '8005']
b = {k: r['out'].split()[1] for k, r in O('box').items() if k.count(' ') == 3}; assert len(b) == 16 and list(b.values()).count('200') == 1 and list(b.values()).count('403') == 1; there('one for each of the 16 combinations')
k = O('back'); there('photo 1 taken, 2 credits paid'); there('photo 2 taken, 4 credits paid'); there('Invalid or expired requestState'); there('5 × 80 = 400 ms. Then 10 × 80 = 800 ms. Together 1,200 ms'); print(n, 'places on the page agree')
