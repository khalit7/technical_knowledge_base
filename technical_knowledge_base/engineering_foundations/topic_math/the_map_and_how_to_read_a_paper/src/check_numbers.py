"""The page's numbers, links and anchors against their sources. Run after build.sh: python3 -B src/check_numbers.py
1. every "a × b + c = d" chain in digits (Reading and Advanced) is worked out again at its printed precision; 2. the numbers of out/numbers.json that the text quotes are on the page;
3. titles, sentences, quoted numbers and section numbers stand on the lessons' built pages; 4. every link n:<id>#anchor finds its page and its anchor (lesson 11 by its folder, until pages.json has it)."""
import html, json, os, re, sys, glob
H = os.path.dirname(os.path.abspath(__file__)); KB = os.path.abspath(H + '/../../../..'); LS = json.load(open(H + '/lessons.json')); full = open(H + '/../index.html').read(); bad = 0; n = dict(chains=0, numbers=0, lessons=0, links=0)
def fail(*a):
    global bad
    bad += 1; print(*a)
def flat(c):
    c = re.sub(r'<script.*?</script>|<style.*?</style>|<svg.*?</svg>|<span class="vh">.*?</span>', '', c, flags=re.S)
    return re.sub(r'[ \u00a0]+', ' ', html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<(?=/?(?:td|th|p|li|tr|div|h\d|summary|br)\b)', '\n<', c)))).replace('−', '-')
page = flat(full[full.index('id="t-read"'):full.index('id="t-notation"')]); adv = flat(full[full.index('id="t-adv"'):full.index('id="t-grad"')])
num = r'\(?-?(?:\d+(?:\.\d+)?|[½¼])[²]?\)?'; fr = lambda s: s.replace('½', '0.5').replace('¼', '0.25').replace('²', '**2').replace('×', '*').replace('÷', '/')
for line in (page + adv).split('\n'):
    for m in re.finditer(rf'(?<![\w.(×÷+/√-])({num}(?: [×÷+-] {num})+) = (-?\d+(?:\.\d+)?)(?!\d|\.\d| [×÷+-])', line):
        if line[:m.start()].rstrip()[-1:] in tuple('×÷+-/√(') or line[:m.start()].endswith('ln '): continue
        try: v = eval(fr(m[1]))
        except SyntaxError: continue
        n['chains'] += 1; d = len(m[2].partition('.')[2])
        if abs(v - float(m[2])) > .5 * 10 ** -d + 1e-9: fail('ARITHMETIC', m[0], 'is', v)
for s in '0.635 -0.153 0.788 0.687 0.375 0.693 0.170 0.035 0.134 0.212 0.00132 1.658 1.040 0.618 -1.309 0.0102 0.0117 0.029 0.050 0.657 -1.546 -2.203 -1.931 0.272 -6.726 0.35 0.418 1.155 0.576 0.144 0.856 0.731 0.655 0.0004 0.1438 0.1344 0.0094'.split():
    n['numbers'] += 1
    if not re.search(r'(?<![\d.])' + re.escape(s) + r'(?!\d|\.\d)', page): fail('NOT ON PAGE', s)
T = os.path.join(KB, 'engineering_foundations/topic_math'); cache = {}
def built(folder):
    if folder not in cache: cache[folder] = open(os.path.join(folder, 'index.html')).read()
    return cache[folder]
norm = lambda s: re.sub(r'\W+', ' ', s).lower().strip()
rows = re.findall(r'<tr[^>]*>.*?</tr>', full[full.index('id="mp-course"'):full.index('id="mp-map"')], flags=re.S)
for r in rows:
    m = re.search(r'<a [^>]*>(\d+) (.*?)</a>', r); s = re.search(r'<(?:em|i|span)[^>]*class="[^"]*sl[^"]*"[^>]*>(.*?)</', r)
    if not m: continue
    L = LS[m[1]]; f = L['folder'] if os.path.isabs(L['folder']) else os.path.join(T, L['folder']); b = norm(flat(built(f))); n['lessons'] += 1
    if norm(html.unescape(m[2])) not in b: fail('TITLE', m[1], m[2])
    if s and norm(html.unescape(re.sub('<[^>]+>', '', s[1]))) not in b: fail('SENTENCE', m[1], s[1])
QUOTED = {0: '1.773 0.571 0.259 0.170', 1: '0.665 0.245 0.090 2.408', 2: '0.827', 5: '0.728', 6: '1.330', 7: '0.6 0.5', 9: '2.449 0.270', 10: '0.970 2.06 0.182 23 12',  12: '1.658', 13: '0.00132 0.0156 2.071 1.933 2.057', 14: '1.040 0.618 1.658 0.212 0.576', 15: '2.77',
          16: '0.829 0.207 0.180 0.174', 17: '2.802 0.274 0.475 24 -0.028 0.417 0.724 0.00118 0.00108', 18: '0.313 65504', 19: '5.5', 20: '-0.693 0.144 -0.837 0.657 -1.546 -2.203 -1.931 0.272', 21: '0.3658 5.2'}      # lesson -> numbers this page quotes from it
for k, L in LS.items():
    pass
    f = L['folder'] if os.path.isabs(L['folder']) else os.path.join(T, L['folder']); b = built(f); w = re.sub(r'(?<=\d),(?=\d{3})', '', flat(b))
    for v in QUOTED.get(int(k), '').split():
        n['numbers'] += 1
        if not re.search(r'(?<![\d.])' + re.escape(v) + r'(?!\d|\.\d)', w): fail('NOT IN LESSON', k, v)
        if not re.search(r'(?<![\d.])' + re.escape(v) + r'(?!\d|\.\d)', re.sub(r'(?<=\d),(?=\d{3})', '', page)): fail('NOT HERE', k, v)
    for a, num_ in L['sections'].items():       # the heading's number on the lesson's page
        m = re.search(rf'id="{a}".{{0,400}}?<span class="num">(\d+)', b, flags=re.S); n['sections'] = n.get('sections', 0) + 1
        if not m or int(m[1]) != num_: fail('SECTION', k, a, num_, m and m[1])
ids = {}
def walk(o):
    if isinstance(o, dict):
        i = o.get('notion_id') or o.get('id'); p = o.get('path')
        if i and p: ids[i.replace('-', '')] = os.path.join(KB, p.removeprefix('technical_knowledge_base/'))
        for v in o.values(): walk(v)
    elif isinstance(o, list): [walk(v) for v in o]
walk(json.load(open(KB + '/pages.json'))); own = set(re.findall(r'\bid="([^"]+)"', full))
body = re.sub(r'<script.*?</script>', '', full, flags=re.S)
for i, a in sorted(set(re.findall(r'app\.notion\.com/p/([0-9a-zA-Z]+)(?:#([\w-]+))?"', body))):
    n['links'] += 1
    if i not in ids: fail('NO PAGE', i, a); continue
    if a and f'id="{a}"' not in built(ids[i]): fail('NO ANCHOR', ids[i].split('/')[-1], a)
for a in set(re.findall(r'(?:data-to="|href="#)([\w-]+)"', body)):
    if a not in own: fail('NO TARGET HERE', a)
print(n, 'problems', bad); sys.exit(bool(bad))
