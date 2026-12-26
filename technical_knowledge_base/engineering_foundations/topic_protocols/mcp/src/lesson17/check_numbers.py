"""The numbers and quoted behaviour in the lesson's text against the recorded runs (out/*.json).  python3 lesson17/check_numbers.py"""
import html, json, os, re, statistics as st
H = os.path.dirname(os.path.realpath(__file__)); D = lambda n: json.load(open(f'{H}/out/{n}.json'))
t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<(script|style)\b.*?</\1>', ' ', open(H + '/../../index.html').read().split('id="t-adv"')[0], flags=re.S)))); t = re.sub(r' ([,.:;)])', r'\1', t); bad = []
def ok(name, cond, *phrases):
    miss = [p for p in phrases if p not in t]; print('ok  ' if cond and not miss else 'BAD ', name, *miss); (cond and not miss) or bad.append(name)
o, m, s, b = D('opening'), D('messages'), D('stray'), D('box'); line = lambda k, i: m[k]['lines'][i]
ok('no sky in the client', o['sky_in_client'] == 0 and 'sky' not in open(H + '/ask_any.py').read().lower(), 'The word "sky" does not occur in it')
q = D('order')['back']; ok('answer 2 first', [json.loads(l)['id'] for _, l in q] == [2, 1] and q[0][0] == .002 and .49 < q[1][0] < .52, '2 thousandths of a second')
M = s['medians']; ok('a glued print', M['half'] == 10.41 and M['none'] == .67 and max(M['line'], M['tool']) < .75 and all('blue' in r['out'] for k in ('line', 'half', 'tool', 'late') for r in s[k]['runs']) and s['half, no first question']['code'] == 'stopped by us' and s['half, no first question']['s'] > 60, '10.4 seconds, not 0.7', 'after 60 seconds of waiting we stopped the program')
w = s['half wire']['lines']; ok('what crossed', w[1]['line'].startswith('starting ... {') and json.loads(w[4]['line'])['id'] == 3 and json.loads(w[4]['line'])['method'] == 'server/discover' and [json.loads(x['line'])['method'] for x in s['half wire']['lines'] if x['dir'] == 'up'][0] == 'server/discover')
z = D('two')['start and call, ms']; ok('start and call', st.median(int(x[0]) for x in z) == 265 and round(st.median(float(x[1]) for x in z), 1) == .3, '265 thousandths', '0.3 thousandths (middle of five runs)')
ok('two generations', [x['bytes'] for x in m['old']['lines']] == [153, 250, 55, 47, 323, 108, 132] and [x['bytes'] for x in m['modern']['lines']][:6] == [246, 341, 241, 466, 291, 242] and 291 - 108 == 183, '291 bytes, not 108', 'The 183 more')
ok('http: the same line', D('http')['out'].split('\n\n', 1)[1] == D('terminal')['out'].strip() and ' 400 ' in D('http')['less']['Mcp-Name'][:20], 'without Mcp-Name this server answered 400')
ok('the box', len(b) >= 14 and not b['not json']['back'] and not b['no id']['back'] and 'Input should be a valid string' in b['number']['back'][0][1] and 'Unknown tool: look_at_sea' in b['unknown tool']['back'][0][1])
ok('other exceptions', 'result:      Error executing tool look_at_sky\n' in D('edges')['other']['out'], 'only "Error executing tool look_at_sky"')
U = [json.loads(x['line']) for x in w if x['dir'] == 'up']; ok('the five questions', [(x['id'], x['method']) for x in U] == [(1, 'server/discover'), (2, 'initialize'), (3, 'server/discover'), (4, 'tools/list'), (5, 'tools/call')] and 'not accepted' in w[3]['line'])
ok('the usual three', [json.loads(x['line'])['method'] for x in m['modern']['lines'][:6:2]] == ['server/discover', 'tools/list', 'tools/call'])
T = D('trouble'); K = T['dies, ask_any']; ok('a crash', all('ConnectionClosedError' in r['err'] for r in K) and round(st.median(r['s'] for r in K), 1) == .6, 'the whole run took 0.6 seconds')
h = T['hangs, limit 3']; ok('a hang', 'RequestTimeoutError' in h['out'] and [json.loads(x['line'])['method'] for x in h['lines'] if x['dir'] == 'up'] == ['server/discover', 'tools/list', 'tools/call', 'notifications/cancelled'])
ok('no flush', T['half without flush, wire']['lines'][-1]['line'] == 'starting ... ' and T['glued, limit 3']['s'] > 10 and 'blue' in T['glued, limit 3']['out'] and round(st.median(r['s'] for r in T['half without flush']), 1) == .7 and 'RequestTimeoutError' in T['glued, no discover, limit 3']['out'], 'cost no time here (0.7 seconds)')
F = D('forms'); ok('what the form lets through', all('is_error:    False' in F[k]['out'] for k in ('text', 'high', 'extra')) and '"maximum": 23, "minimum": 0' in F['range']['out'] and 'less than or equal to 23' in F['range']['out'])
C = json.load(open(H + '/../lab/out/compat.json'))[5]; ok('an older server', '1.30.0' in C['server'] and '-32602' in C['wire'][1]['line'] and '"initialize"' in C['wire'][2]['line'])
ok('versions', D('versions')['mcp'] == '2.4.1' and D('versions')['python'] == '3.13.5' and D('versions')['curl'] == '8.14.1', 'Python 3.13.5 with mcp 2.4.1, curl 8.14.1')
print('problems', len(bad)); raise SystemExit(bool(bad))
