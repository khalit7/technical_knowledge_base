"""Every number that the text of lesson 7 states, from the runs in out/ or by calculation.  python3 lesson7/check_numbers.py"""
import datetime as dt, html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); D = {n[:-5]: json.load(open(f'{H}/out/{n}')) for n in os.listdir(H + '/out')}; bad = 0
page = open(H + '/../../index.html').read(); a = page.index('id="t-read"'); t = html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', re.sub(r'<svg.*?</svg>', '', page[a:page.index('id="t-adv"', a)], flags=re.S)))).replace('\xa0', ' ')
def ok(name, c):
    global bad
    if not c: bad += 1; print('WRONG', name)
def says(*S):
    for s in S: ok('text: ' + s, s in t)
num = lambda w: sum(w.encode()) % 69
# the toy
ok('words', (sum(b'blue'), num('blue'), sum(b'pink'), num('pink'), sum(b'on'), num('on'), num('no')) == (424, 10, 434, 20, 221, 14, 14)); ok('letters', list(b'blue') == [98, 108, 117, 101] and list(b'pink') == [112, 105, 110, 107])
for x, k, y in ((100, 1, 31), (961, 13, 64), (4096, 59, 25), (250, 3, 43), (1849, 26, 55), (3025, 43, 58), (2494, 36, 10), (424, 6, 10), (434, 6, 20), (221, 3, 14)): ok(f'{x} of 69', x - k * 69 == y)
ok('pair', all(pow(pow(m, 9, 69), 5, 69) == m for m in range(69)) and pow(10, 9, 69) == 43 and pow(43, 5, 69) == 10 and all(pow(m, 23, 69) == m for m in range(69)) and 9 * 5 == 2 * 22 + 1); ok('RSA-2048', len(str(2 ** 2048)) == 617)
# certificate and list
C, K, E, O, S, B, X = (D[k] for k in ('chain', 'copied', 'errors', 'off', 'stolen', 'both', 'box')); day = lambda s, k: dt.datetime.strptime(re.search(k + r'\s*[=:]\s*(\w+ +\d+ [\d:]+ \d+)', s)[1], '%b %d %H:%M:%S %Y')
n, m = day(C['leaf'], 'notBefore'), day(C['leaf'], 'notAfter'); ok('45 days', (m - n).days == 45 and n.date() == dt.date(2026, 12, 16) and m.date() == dt.date(2027, 1, 30) and (n + dt.timedelta(30)).date() == dt.date(2027, 1, 15)); ok('sizes', C['bytes']['public'] == 65); ok('149', C['list']['authorities'] == 149 and C['list']['self_signed'] == 149 and C['list']['last'] == 'CN=World Root CA' and not C['list']['root_sent'])
ok('versions', 'httpx 0.29' in C['defaults'] and 'curl/8.14.1' in O['curl -k']['impostor']); ok('novar', 'local issuer' in C['without_variable']); says('149 entries', '148 came with the system', '45 days, 15 to the end of December and 30 in January', '(65 bytes)', f"({C['bytes']['signature']} bytes)")
# the impostor
c = K['copied certificate, own key']; ok('copy', K['same bytes as the real one'] and K['certificates copied'] == 2 and 'bad signature' in c['python'] and 'provider signature failure' in c['curl_line'] and 'question' not in c['impostor'])
ok('tries', 'self-signed certificate' in K['own certificate for chat.test, signed by himself']['python'] and 'Hostname mismatch' in K['genuine certificate for shop.test']['python']); s = K['copied certificate, stolen key']; ok('stolen key', s['python'] == 'The sky is blue.' and 'blue' in s['curl'] and s['impostor'].count('What colour') == 2)
ok('expired', re.search(r'NotAfter: (Dec 23)', E['expired']['chain'][2])[1] == 'Dec 23'); ok('curl 60', all(E[k]['curl_code'] == 60 for k in E if k != 'good'))
ok('off', 'self-signed' in O['check on']['python'] and 'question' not in O['check on']['impostor'] and O['verify=False']['python'] == 'The sky is blue.' and 'What colour' in O['curl -k']['impostor'] and 'bad signature' in O['verify=False, copied certificate, own key']['python'])
w = O['own authority']; ok('cure', 'local issuer' in w['before'] and w['after'] == 'The sky is blue.' and 'blue' in w['curl'] and 'self-signed' in w['impostor']); ok('revoked', S['nobody looks']['python'] == 'The sky is blue.' and 'blue' in S['nobody looks']['curl'] and S['curl with the list'].endswith('certificate revoked'))
ok('both', 'certificate required' in B['no certificate'] and B['front.test'].endswith('200') and B['notebook.test'].endswith('403')); ok('72', len(X) == 72 == 3 * 3 * 2 * 2 * 2); says('72 in all')
N, Q, R = D['names'], D['refused'], D['real']; ok('CN only', 'hello' in N['only CN']['curl'] and 'hello' in N['only CN']['httpx'] and 'mismatch' in N['only CN']['requests'] and N['only CN']['requests version'] == '2.34.2'); ok('root', len({l.split('=', 1)[1] for l in N['root'].split('\n')}) == 1)
ok('folder', ['issuer' in v for v in N['cacert and the folder'].values()] == [True, False, True]); ok('refused', Q['door'] == 40 and sorted((k.split(':')[0], v) for k, v in Q['said'].items()) == [('long', 20), ('short', 20)] and all(('Broken pipe' if k.startswith('long') else 'certificate required') in k for k in Q['said'])); ok('real', R['upwards'][-1]['issuer_on_list'])
# the order in which the two programs check, from the box
kind = lambda s: next((k for k, p in (('chain', 'issuer'), ('name', 'name matches|mismatch, cert'), ('proof', 'signature'), ('date', 'expired|not yet')) if re.search(p, s)), None)
for i, order in ((0, ('chain', 'date', 'proof', 'name')), (1, ('chain', 'name', 'date', 'proof'))):
    for k, v in X.items():
        nm, d, ch, l, key = k.split(); wrong = {'chain': ch == 'leaf' or l == 'lacks', 'name': nm != 'chat.test', 'date': d != 'valid', 'proof': key == 'no'}; ok(f'order {i} {k}', kind(v[i]) == next((q for q in order if wrong[q]), None))
# lifetimes and the problem at the end
ok('sums', 365 // 47 == 7 and round(365 / 47) == 8 and 160 / 24 < 7 and 47 / 7 < 7 and 12.9 < 398 / 30.4 < 13.2 and (dt.date(2027, 1, 30) - dt.date(2027, 1, 10)).days == 20); says('about 8 times a year', '20 days after the theft', 'under 7 weeks')
print('wrong', bad); sys.exit(bad > 0)
