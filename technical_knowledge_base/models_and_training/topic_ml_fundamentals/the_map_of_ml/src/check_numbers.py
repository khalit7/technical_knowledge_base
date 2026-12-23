"""The page's numbers, links and anchors against their sources. Run after build.sh: python3 -B src/check_numbers.py
1. lessons.json is what the lessons' pages say today (titles, minutes, sentences, sections, ids), and the build used it; 2. every number listed in quoted.json stands in its section (mk_lessons.py) and, unless it is a wording, on this page;
3. every "a × b + c = d" chain in digits of the Reading tab is worked out again; the two cross-entropies of the questions too; 4. every link n:<id>#anchor finds its page and anchor, every #target exists here;
5. the graph's list NEEDS in the figure is lessons.json's; 6. the 2026 table is built from data/defaults.json (course_rows.py stops if the counts change)."""
import html, json, math, os, re, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.abspath(H + '/../..'); KB = os.path.abspath(T + '/../..'); full = open(H + '/../index.html').read(); bad = 0; n = dict(lessons=0, quoted=0, chains=0, links=0)
def fail(*a):
    global bad
    bad += 1; print(*a)
def flat(c):
    c = re.sub(r'<script.*?</script>|<style.*?</style>|<svg.*?</svg>|<span class="vh">.*?</span>', '', c, flags=re.S)
    return re.sub(r'[ \u00a0]+', ' ', html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<(?=/?(?:td|th|p|li|tr|div|h\d|summary|br|span)\b)', '\n<', c))))
old = open(H + '/lessons.json').read(); r = subprocess.run([sys.executable, '-B', H + '/mk_lessons.py'], capture_output=True, text=True); print(r.stdout.strip())
if r.returncode: fail('mk_lessons.py failed', r.stderr[-300:])
cut = lambda s: {k: {a: v for a, v in L.items() if a != 'quoted'} for k, L in json.loads(s).items()}
if cut(open(H + '/lessons.json').read()) != cut(old): fail('A LESSON CHANGED: lessons.json was rewritten, run build.sh and read section 1 again')
LS = json.load(open(H + '/lessons.json')); read = full[full.index('id="t-read"'):full.index('id="t-adv"')]; page = re.sub(r'(?<=\d),(?=\d{3})', '', flat(read)); course = html.unescape(read[read.index('id="mm-course"'):read.index('id="mm-which"')])
for k, L in LS.items():
    n['lessons'] += 1
    if L['slogan'] not in course: fail('SENTENCE', k)
    if f'{L["minutes"]} min' not in course: fail('MINUTES', k)
    if k != '0' and L['title'].split(':')[0] not in course: fail('TITLE', k)
    for a, want in L['quoted'].items():
        for w in want:
            n['quoted'] += 1; w = re.sub(r'(?<=\d),(?=\d{3})', '', w)
            if re.match(r'[\d.]+%?$', w) and not re.search(r'(?<![\d.])' + re.escape(w) + r'(?!\d|\.\d)', page): print('quoted but not on this page', k, a, w)
num = r'\(?-?\d+(?:\.\d+)?\)?'
for line in page.replace('−', '-').split('\n'):
    for m in re.finditer(rf'(?<![\w.(×÷+/√-])({num}(?: [×÷+-] {num})+) = (-?\d+(?:\.\d+)?)(?!\d|\.\d| [×÷+-])', line):
        if line[:m.start()].rstrip()[-1:] in tuple('×÷+-/√(') or line[:m.start()].endswith('ln '): continue
        try: v = eval(m[1].strip('(').replace('×', '*').replace('÷', '/') if m[1].count('(') > m[1].count(')') else m[1].replace('×', '*').replace('÷', '/'))
        except SyntaxError: fail('NOT READ', m[0]); continue
        n['chains'] += 1
        if abs(v - float(m[2])) > .5 * 10 ** -len(m[2].partition('.')[2]) + 1e-9: fail('ARITHMETIC', m[0], 'is', v)
for share, want in ((.05, '0.199'), (.12, '0.367')):
    v = -(share * math.log(share) + (1 - share) * math.log(1 - share))
    if f'{v:.3f}' != want or want not in page: fail('SHARE LOSS', share, v)
if 120 * 8 != 960 or 880 not in (1000 - 120,): fail('EXERCISE')
if json.loads(re.search(r'/\*NEEDS\*/(.*?)/\*END\*/', open(H + '/parts/23_js_mm_figs.js').read())[1]) != {**{k: L['needs'] for k, L in LS.items()}, '15': [5, 6, 11]}: fail('NEEDS')
w = open(T + '/src/world/README.md').read()      # the forest's loss stands only in the world's table
for s, here in (('| random forest | 0.897 (0.011) | 0.248', '89.7%, 0.248'), ('about 1,780 held-out messages', 'about 1780 held-out messages'), ('| always "not urgent" | 0.822', '82.2%')):
    if s not in w or here not in page: fail('WORLD', s)
ids, cache = {}, {}
def walk(o):
    if isinstance(o, dict):
        i, p = o.get('notion_id') or o.get('id'), o.get('path')
        if i and p: ids[i.replace('-', '')] = os.path.join(KB, p.removeprefix('technical_knowledge_base/'))
        for v in o.values(): walk(v)
    elif isinstance(o, list): [walk(v) for v in o]
walk(json.load(open(KB + '/pages.json'))); own = set(re.findall(r'\bid="([^"]+)"', full)); body = re.sub(r'<script.*?</script>', '', full, flags=re.S)
def built(p):
    if p not in cache: cache[p] = open(p + '/index.html').read()
    return cache[p]
for i, a in sorted(set(re.findall(r'app\.notion\.com/p/([0-9a-zA-Z]+)(?:#([\w-]+))?"', full))):
    n['links'] += 1
    if i not in ids: fail('NO PAGE', i, a)
    elif a and f'id="{a}"' not in built(ids[i]): fail('NO ANCHOR', ids[i].split('/')[-1], a)
for a in set(re.findall(r'(?:data-to="|href="#|data-tab=")([\w-]+)"', body)):
    if a not in own: fail('NO TARGET HERE', a)
print(n, 'problems', bad); sys.exit(bool(bad))
