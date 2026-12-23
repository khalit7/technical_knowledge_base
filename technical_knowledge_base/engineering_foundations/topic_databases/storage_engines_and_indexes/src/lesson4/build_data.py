"""Writes ../parts/50_js_pi_data.js (window.PID, what the lesson's figures draw) from l4.json; and, called by build.sh with a file, prints it with
@@OUT part|key@@ replaced by PostgreSQL's recorded output and @@T@@ by the reading time in time.txt.   python3 lesson4/build_data.py [html file ...]"""
import html, json, os, re, statistics, sys
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l4.json')); med = lambda r, k: statistics.median(x[k] for x in r)
if len(sys.argv) == 1:
    P = D['read']['page of the chat']; N = D['no']; b = sorted(D['insert']['after message 5000000']['5 indexes']['1,000 messages'], key=lambda x: x['pages changed'])[2]['by part']   # the middle batch, by part
    cost = [['table', sum(v for k, v in b.items() if k.split(' ')[0] == 'grown')]] + [[i, b['grown_' + i]] for i in ('id', 'chat_id', 'tokens')] + [['other two', b['grown_sent_at'] + b['grown_reply_to']]]
    J = {'page': {k: P[k] for k in ('lower', 'upper', 'items')}, 'table': D['read']['table pages'], 'chat': sorted({int(m[0].strip('()').split(',')[0]) for m in D['read']['its messages']}),
         'perPage': [int(m[0].strip('()').split(',')[0]) for m in D['read']['its messages']],
         'tokens': [[v['rows'], v['pages by the index'], 0 if v['chosen'][0].startswith('Seq') else 1] for v in N['tokens'].values()], 'sent': [[v['rows'], v['pages by the index'], 0 if v['chosen'][0].startswith('Seq') else 1] for v in N['sent_at'].values()],
         'sorted': D['rows']['sorted by chat']['messages on each table page'],
         'cost': cost, 'short': D['settings']['short messages on pages 78,000 to 78,039'], 'walk': [{k: p.get(k) for k in ('page', 'entries', 'chosen', 'around')} for p in D['tree']['walk to the first message']['path']]}
    open(H + '/../parts/50_js_pi_data.js', 'w').write('// written by src/lesson4/build_data.py from l4.json (PostgreSQL 18.7)\nwindow.PID=' + json.dumps(J, separators=(',', ':')) + ';\n'); sys.exit()
def out(m):
    v = D
    for k in m.group(1).split('|'): v = v[k]
    return html.escape(v, quote=False)
for f in sys.argv[1:]: sys.stdout.write(re.sub(r'@@OUT (.*?)@@', out, open(f).read()).replace('@@T@@', open(H + '/time.txt').read().strip()))
