"""Writes ../parts/50_js_fq_data.js (window.FQL, what the lesson's figures draw) from l6.json; and, called by build.sh with files, prints them with these marks replaced:
@@OUT a|b@@ the recorded text at that place of l6.json; @@PLAN a|b@@ that plan without prices, widths and the lines about index searches;
@@LINES a|b#p;q@@ the lines of that plan that match a pattern; @@HOUR key@@ the rows of the statement list of one replay; @@LOOP case|step@@ the strip of the loop; @@T@@ the reading time in time.txt."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l6.json')); n = '{:,}'.format
NAME = {'list': 'start screen: the latest 20 chats', 'last': 'the last message of one chat', 'one': 'start screen, in one statement', 'day': 'the daily report', 'month': 'the export of a month, with titles', 'export': 'the newest messages, 50 at a time'}
STATE = [('before', 'at the start'), ('1 index', 'index with the order'), ('2 one query', 'one statement per screen'), ('3 range', 'range in the report'), ('4 keyset', 'keyset'), ('5 memory', 'more memory')]
# the canonical replay before the repairs is the one with the middle total time; calls and pages are the same in all three
R = {k: sorted(D['hour'][k], key=lambda r: r['total ms'])[len(D['hour'][k]) // 2] for k, _ in STATE}
LOOP = {'loop': ['which statement costs most in total?', 'what does it do, with real values?', 'one repair', 'the same work again: better?'],
 'index': ['the list of chats: 73% of all pages', 'user 778: 10,099 rows sorted for 20', 'an index that has the order', '5,792 pages, now 13'],
 'n1': ['163,323 calls, 8 per screen', 'nothing wrong: 4 pages', 'one statement per screen', '183,825 statements, now 20,502'],
 'day': ['one call, 158,069 pages', '9,990,641 rows thrown away', 'the day as a range of times', '158,069 pages, now 187'],
 'export': ['500 calls, 125,521 pages', '25,000 rows read to show 50', 'continue after the last row', '125,521 pages, now 2,482'],
 'month': ['12,302 temporary pages', 'the dict did not fit in 8 MB', '32 MB for this one job', 'no spill: 245 ms, now 151']}


def ms(x): return n(round(x)) if x >= 10 else f'{x:.2f}' if x >= .05 else f'{x:.3f}'


if len(sys.argv) == 1:
    J = {'names': NAME, 'states': [{'nm': nm, 'key': k, 'pages': R[k]['pages'], 'trips': R[k]['round trips'], 'ms': R[k]['total ms'], 'by': {s['key']: s['pages'] for s in R[k]['statements']}} for k, nm in STATE],
         'before': [{k: s[k] for k in ('key', 'calls', 'pages', 'total ms', 'mean ms')} for s in R['before']['statements']],
         'export': {k: [v['offset']['pages'], v['keyset']['pages']] for k, v in D['cases']['export']['screens'].items()}, 'daypages': [D['cases']['day']['table pages'][0], len(D['cases']['day']['table pages'])]}
    open(H + '/../parts/50_js_fq_data.js', 'w').write('// written by src/lesson6/build_data.py from l6.json (PostgreSQL 18.7)\nwindow.FQL=' + json.dumps(J, separators=(',', ':')).replace('</', '<\\/') + ';\n'); sys.exit()


def get(k):
    v = D
    for x in k.split('|'): v = v[int(x)] if isinstance(v, list) else v[x]
    return v


def plan(k):
    t = '\n'.join(re.sub(r'cost=\S+ | width=\d+|Buckets: \d+  ', '', l) for l in get(k).split('\n') if not re.match(r'^\s*(Index Searches|Batches)', l))
    t = re.sub(r"::timestamp with time zone| 00:00:00\+00", '', t)
    t = '\n'.join(re.sub(r'^(\s*(?:-> +)?)(.*?)  (\(rows=.*)$', lambda m: m[1] + m[2] + '\n' + ' ' * (len(m[1]) + 2) + m[3], l) if len(l) > 66 else l for l in t.split('\n'))
    return t


def lines(k):
    """Only the plan lines that match one of the patterns behind #, and the (rows=...) line that belongs to a step."""
    k, pats = k.split('#'); L = plan(k).split('\n'); keep = [i for i, l in enumerate(L) if any(re.search(p, l) for p in pats.split(';'))]
    return '\n'.join(L[i] for i in keep)


def hour(k): return ''.join(f'<tr{" class=on" if i == 0 else ""}><td>{NAME[s["key"]]}</td><td class="n">{n(s["calls"])}</td><td class="n">{ms(s["mean ms"])}</td><td class="n">{n(s["total ms"])}</td><td class="n">{n(s["pages"])}</td></tr>\n' for i, s in enumerate(R[k]['statements']))
def loop(k): c, on = k.split('|'); return '<ol class="fq-loop" aria-label="The loop">' + ''.join(f'<li class="{"on" if str(i + 1) in on else "did"}"><b>{i + 1} {b}</b>{t}</li>' for i, (b, t) in enumerate(zip(('Find', 'Explain', 'Change', 'Check'), LOOP[c]))) + '</ol>'


for f in sys.argv[1:]:
    s = open(f).read(); esc = lambda g: lambda m: html.escape(g(m.group(1)).rstrip('\n'), quote=False)
    s = re.sub(r'@@OUT (.*?)@@', esc(get), s); s = re.sub(r'@@PLAN (.*?)@@', esc(plan), s); s = re.sub(r'@@LINES (.*?)@@', esc(lines), s); s = re.sub(r'@@HOUR (.*?)@@', lambda m: hour(m.group(1)), s); s = re.sub(r'@@LOOP (.*?)@@', lambda m: loop(m.group(1)), s)
    sys.stdout.write(s.replace('@@T@@', open(H + '/time.txt').read().strip()))
