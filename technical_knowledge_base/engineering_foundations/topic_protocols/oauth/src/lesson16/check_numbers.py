"""Recalculates what the lesson works out in words, from the runs and from the built page. python3 lesson16/check_numbers.py"""
import base64, hashlib, html, json, os, re
H = os.path.dirname(os.path.realpath(__file__)); O = lambda n: json.load(open(f'{H}/out/{n}.json')); page = open(H + '/../../index.html').read()
t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', page, flags=re.S)))); n = 0
def there(s):
    global n; n += 1; assert s in t, 'not on the page: ' + s
f = O('flow'); v, c = f['request']['code_verifier'], f['asked']['code_challenge']; assert base64.urlsafe_b64encode(hashlib.sha256(v.encode()).digest()).decode().rstrip('=') == c; there('code_challenge = ' + c); there('code_verifier = ' + v); assert t.count(c) >= 3
there(f"{f['content']['exp']} − {f['content']['iat']} = 300"); assert f['content']['exp'] - f['content']['iat'] == 300 == f['answer']['expires_in']
L = O('life'); T = [r['at'] for r in L['rows']]; end = L['second_made_at'] + 300; there(f'{end - T[4]:.0f} seconds after the removal'); [there(f'{x:.0f} s') for x in T]; assert T[1] < 300 < T[2] and T[6] < end < T[7] and T[8] / 60 > 10
b = O('box'); st = [b[k]['status'] if 'status' in b[k] else b[k]['page']['status'] for k in b]; assert len(st) == 10 and st.count(200) == 3 and st.count(401) == 1; there('Ten requests come in')
k = O('kinds')['out']; assert k.count('accepted') == 6 and k.count('refused') == 2; there(O('nobody')['device']['out'].split('"user_code": "')[1][:9]); print(n, 'places on the page agree')
