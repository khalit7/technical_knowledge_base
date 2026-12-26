"""Recalculates the numbers that the lesson works out in words, and compares them with the page. python3 lesson15/check_numbers.py"""
import base64, hashlib, html, json, os, re
H = os.path.dirname(os.path.realpath(__file__)); O = lambda n: json.load(open(f'{H}/out/{n}.json'))
t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', ''.join(open(f'{H}/../parts/20_read_{c}.html').read() for c in 'abcde')))); page = open(H + '/../../index.html').read(); n = 0
def there(s, x=None):
    global n; n += 1; assert s in (x or t), 'not on the page: ' + s
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_'; v = [A.index(c) for c in 'eyJh']; bits = ''.join(f'{x:06b}' for x in v); by = [int(bits[i:i + 8], 2) for i in (0, 8, 16)]
there(', '.join(f'{c} = {x}' for c, x in zip('eyJh', v))); there(' '.join(f'{x:06b}' for x in v)); there(' '.join(bits[i:i + 8] for i in (0, 8, 16))); there(', '.join(map(str, by)) + ': the characters ' + bytes(by).decode()); assert O('tamper')['token'].startswith('eyJh')
assert f'{2**128:.1e}' == '3.4e+38'; s = 2**128 / 1e18; assert f'{s:.1e}' == '3.4e+20' and f'{365 * 86400:.1e}' == '3.2e+07' and 0.9e13 < s / (365 * 86400) < 1.2e13; there('about 1013 years'); there('3.4 × 1020 seconds')
for k, p in zip(('demo-key-ana-not-real', 'demo-key-ana-not-reel'), O('key')['prints']): assert hashlib.sha256(k.encode()).hexdigest() == p['out'].split()[0]; there(p['out'].split()[0], page); there(p['out'][:8], page)
c = json.loads(O('tamper')['content']); assert c['exp'] - c['iat'] == 3; there(f"{c['exp']} − {c['iat']} = 3 seconds", re.sub(r'<[^>]+>', '', page))
assert 16 * 8 == 128 and len(base64.urlsafe_b64encode(b'x' * 16).rstrip(b'=')) == 22; there('128 random bits, a very large random number; the 22 characters'); assert 10 * 60 == 600; there('one request in 600'); there('all @@V boxes@@ combinations'); assert len(O('box')['results']) == 64
q = O('omitted'); assert q['other issuer, issuer not asked'] == q['no end, not required'] == 'accepted: ana' and q['other service, audience not asked'].startswith('InvalidAudience') and q['no method given'].startswith('DecodeError')
q = O('browser')['runs']; assert [('lax' in q[k]['cookies'], 'strict' in q[k]['cookies'], 'none' in q[k]['cookies']) for k in ('own form, POST', 'foreign link, GET', 'foreign form, POST')] == [(True, True, True), (True, False, True), (False, False, True)]; print(n, 'places on the page agree')
