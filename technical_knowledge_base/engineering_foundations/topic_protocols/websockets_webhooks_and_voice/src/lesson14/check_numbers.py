"""The numbers written by hand in the text against the recorded runs (out/*.json) and plain arithmetic.  python3 lesson14/check_numbers.py"""
import html, json, os, re, statistics
H = os.path.dirname(os.path.realpath(__file__)); D = lambda n: json.load(open(f'{H}/out/{n}.json')); med = statistics.median
t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<(script|style)\b.*?</\1>', ' ', open(H + '/../../index.html').read(), flags=re.S)))); bad = []
def ok(name, cond, *phrases):
    miss = [p for p in phrases if p not in t]; print('ok  ' if cond and not miss else 'BAD ', name, *miss); (cond and not miss) or bad.append(name)
L, Q, O, J, C, S, P, I, R = (D(k) for k in ('live', 'quiet', 'origin', 'jobs', 'cases', 'sound', 'post', 'inside', 'order')); near = lambda a, b, d=3: abs(a - b) <= d
def runs_ok(r):
    w = [f for f in r['down'] if f['text'].startswith('{"text"')]; e = next(f for f in r['down'] if 'stopped' in f['text'])
    return len(w) == 7 and near(w[0]['ms'], 280) and near(w[5]['ms'], 530) and near(w[6]['ms'], 580) and near(e['ms'], 610) and e['text'] == '{"stopped after": 7}' and near(r['up'][1]['ms'], 530) and near(-r['syn'], 160) and r['worked_out'] in r['answer']
ok('five runs with Stop', len(L['runs']) == 5 and all(map(runs_ok, L['runs'])), '280 + 5 × 50 = 530', '570 + 40 = 610', 'due at 590', '80 ms for the connection and 80 ms for this exchange')
a = L['runs'][1]; ok('frames', a['up'][0]['front'].startswith('81 b1') and a['up'][0]['n'] == 49 == 0xb1 - 128 and a['down'][7]['front'] == '81 14' and a['down'][7]['n'] == 20 and a['bytes'][0] == 196, '1 × 16 + 4 = 20', '177 - 128 = 49', '11 × 16 + 1 = 177', '196 bytes')
ok('close 1000', a['up'][2]['text'] == '03 e8' and 3 * 256 + 232 == 1000)
ok('quiet', 'after 60.0 s' in Q['nobody']['print'] and 'still open' in Q['service']['print'] and len([f for f in Q['service']['down'] if f[1] == 'ping']) == 4 and not Q['nobody']['up'], 'cut after 60.0 s', 'every 20 seconds by itself')
st = lambda k: [O[k][o].split()[1] for o in ('https://chat.test', 'https://other.test', 'None')]; ok('origin', st('with the list') == ['101', '403', '101'] and st('without the list') == ['101'] * 3)
N = J['naive']; ok('puzzle', [round(x) for x, s in N['service'] if re.fullmatch(r'try \d of evt_1', s)] == [0, 10, 25, 50] and [round(x) for x, s in N['receiver'] if s.startswith('mail')] == [8, 18, 33, 58], '5 + 5 = 10, 10 + 5 + 10 = 25, 25 + 5 + 20 = 50', 'four mails', '6 × 20 = 120')
m = lambda k: sum(s.startswith('mail') for _, s in J[k]['receiver']); ok('careful', m('careful') == 1 == m('careful, first answer late') and any('seen before' in s for _, s in J['careful, first answer late']['receiver']), 'One message, one mail')
ok('cases', [c[1] for c in C['cases']] == [200, 200, 401, 401, 401, 401, 401] and [l.split()[0] for l in C['rewritten'].splitlines()] == ['66', '71'], '71 bytes instead of 66', 'Seven messages')
ok('order', [round(x) for x, s in R['receiver'] if 'says' in s] == [3, 5] and all(s.endswith('done') for x, s in R['receiver'] if 'says' in s), 'sent again at 5 s')
ok('inside', 'Failed to connect' in I['from the laptop'] and I['log of the model'].startswith('10.0.0.11 "POST /generate') and '400 Bad Request' in I['checked'] and '202 Accepted' in I['answer'])
tcp = [dict(map(tuple, r)) for r in S['tcp']]; udp = [dict(map(tuple, r)) for r in S['udp']]
ok('sound', near(med(r[25] for r in tcp), 144, 1) and all(140 <= r[25] <= 146 for r in tcp) and all(25 not in r and len(r) == 74 and max(r.values()) < 42 for r in udp) and all(len(r) == 75 for r in tcp) and len({round(tcp[2][i] + i * 20) for i in range(25, 31)}) == 1, 'about 144 ms instead of 40', '60 + 80 = 140 ms', '80 + 20 = 100 ms', '1,000 / 20 = 50', 'the program got six at once')
ok('check yourself', 100 + 200 + 5 * 50 == 550, 'so after 9 or 10')
T = [dict(l.split(': ', 1) for l in x.splitlines() if l.startswith('Webhook-')) for x in P['two tries'].split('POST /hook')[1:]]
ok('signed anew', len(T) == 2 and T[0]['Webhook-Id'] == T[1]['Webhook-Id'] and int(T[1]['Webhook-Timestamp']) - int(T[0]['Webhook-Timestamp']) == 5 and T[0]['Webhook-Signature'] != T[1]['Webhook-Signature'], 'five seconds later')
F = J['mail fails once']; ok('kinds', m('kinds') == 1 and not J['kinds']['errors'] and m('mail fails once') == 1 and len(F['errors']) == 1 and 'evt_1 ' in F['errors'][0])
ok('redirect', '202 Accepted' in I['redirect, answer'] and '10.0.0.11 "GET /generate' in I['redirect, log of the model'], 'it followed, and a call arrived inside', '60 + 80 = 140 ms', '100 + 40 = 140', '140 + 40 = 180 ms', '240 + 6 × 50 = 540')
ok('home', 'evt_1: <urlopen error [Errno 111] Connection refused>' in P['home'])
print('problems', len(bad)); raise SystemExit(bool(bad))
