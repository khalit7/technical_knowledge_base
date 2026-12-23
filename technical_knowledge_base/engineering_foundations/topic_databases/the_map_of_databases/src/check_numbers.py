"""The page's numbers, links, anchors and interview answers against the lessons. Run after build.sh: python3 -B src/check_numbers.py
1. Forward: every wording in quoted.json stands today in its lesson's section (mk_lessons.py), and lessons.json is what the build used.
2. Reverse: every number of the Reading tab and of the drawing stands in a lesson section that the same block links to, or is listed in OWN below with its reason.
3. Every "a × b = c" and "a ÷ b = c" is calculated again. 4. Links: page, anchor and target exist. 5. Interview: every question and sentence stands in its lesson.
It ends with the numbers that rest on lessons 13 to 17."""
import html, json, os, re, subprocess, sys
import interview
from mk_lessons import flat, section, T, FOLDERS, H
KB = os.path.abspath(T + '/../..'); full = open(H + '/../index.html').read(); bad = 0; new = {}
def fail(*a):
    global bad
    bad += 1; print(*a)
OWN = {   # block id: numbers that no lesson states, and why
 'md-start': ('50 20 20,000 1 6 18.7 1,000,000 8,192 10 1 million', 'the wishes; the course\'s setting; the unit'),
 'md-write': ('1 2 9 32 58 90', 'the charge of lesson 2 and the step numbers'),
 'md-wishes': ('60 76 2.5 3.5 5 9,200 20 10 10,000 1,728,000,000 5 32 20,000 86,400 159 63 116 12 1,253 8 182 15 26 19 144 92 3 6 1 2 4 7 100', 'arithmetic, shown and calculated again below; 1,253 and 8: runs/summary_table.py; 182, 15 and 2: runs/parquet_events.py; 60: a row of PostgreSQL, 24 header + 32 data + 4 pointer; x 1.728 billion x 730 days = 76 TB'),
 'md-choose': ('', ''), 'md-kinds': ('15.0 1,294.9 1,440 59 22 11 10 100,000', '59: products in the atlas; 10: ten million messages, the course\'s data; 22: lesson 16, linked in the same list'),
 'md-ans': ('15,000 7,500 14,000 28,000 20,000 5 3.5 1 2 3 4 5 6 7 8 70% 13', 'the wishes; the rule of thumb of lesson 13'),
 'md-num': ('2 18 5,000 384 100 500 61 4 158,069 15.0', '18: since that version (docs); 100 million = 0.2 x 500 million; 61 GB = 10 million x 1,536 x 4 bytes'), 'md-sym': ('2 18 5 1000000 1 0', 'the SQL itself; version'), 'md-words': ('', '')}
old = open(H + '/lessons.json').read(); r = subprocess.run([sys.executable, '-B', H + '/mk_lessons.py'], capture_output=True, text=True); print(r.stdout.strip())
if r.returncode: fail('mk_lessons.py failed', r.stderr[-300:])
if open(H + '/lessons.json').read() != old: fail('A LESSON CHANGED: run build.sh again and read what changed')
LS = json.load(open(H + '/lessons.json')); byid = {L['id']: n for n, L in LS.items() if L['id']}; pages = {n: open(os.path.join(T, FOLDERS[int(n)], 'index.html')).read() for n in LS}
read = full[full.index('id="t-read"'):full.index('id="t-atlas"', full.index('id="t-read"'))]; read = re.sub(r'<details class="md-why" id="md-all">.*?</details>', '', read, flags=re.S)
norm = lambda s: re.sub(r'(?<=\d),(?=\d{3})', '', s)
NUM = r'(?<![\w.#-])\d+(?:,\d{3})*(?:\.\d+)?%?(?![\w]*-?\w*SQL)'
blocks = []; sec = 'md-start'
for m in re.finditer(r'(?:id="(md-[\w-]+)")|<(tr|li|p|pre|div class="md-calc")\b[^>]*>(.*?)</(?:tr|li|p|pre|div)>', read, re.S):
    if m[1]:
        if m[1] in OWN: sec = m[1]
    else: blocks.append((sec, m[2], m[3]))
cnt = 0
for sec, kind, b in blocks:
    links = re.findall(r'app\.notion\.com/p/(\w+)(?:#([\w-]+))?', b); src = []
    for i, a in links:
        if i in byid: src.append((byid[i], section(pages[byid[i]], a) if a else pages[byid[i]]))
    for n in re.findall(r'\blesson (15)\b', flat(b)): src.append((n, pages[n]))
    t = re.sub(r'lessons? \d+(?:, section \d+)?|section \d+|Lessons? \d+|\b400\d\d\b|40P01', '', flat(re.sub(r'<a [^>]*notion.*?</a>', ' ', b, flags=re.S)))
    for w in re.findall(NUM, t):
        if len(norm(w)) == 1 and kind != 'tr': continue
        cnt += 1; own = OWN[sec][0].split()
        hit = [n for n, s in src if re.search(r'(?<![\d.,])' + re.escape(w.rstrip('%')) + r'(?!\d|[.,]\d)', s if isinstance(s, str) else ' '.join(s))]
        if hit:
            for n in hit:
                if int(n) >= 13: new.setdefault(n, []).append(w)
        elif w not in own: fail('NOT IN A LINKED LESSON', sec, w, '|', re.sub(r'\s+', ' ', t)[:140])
page = norm(flat(read)); ch = 0
for m in re.finditer(r'(\d+(?:\.\d+)?)[a-z ]* ([×÷]) (\d+(?:\.\d+)?)[a-z ]* = (?:about )?(\d+(?:\.\d+)?)( GB| MB)?', page):
    v = float(m[1]) * float(m[3]) if m[2] == '×' else float(m[1]) / float(m[3]); v /= {' GB': 1e9, ' MB': 1e6}.get(m[5], 1); ch += 1
    if abs(v - float(m[4])) > .05 * v: fail('ARITHMETIC', m[0], v)
ids = {}
def walk(o):
    if isinstance(o, dict):
        i, p = o.get('notion_id') or o.get('id'), o.get('path')
        if i and p: ids[i.replace('-', '')] = os.path.join(KB, p.removeprefix('technical_knowledge_base/'))
        for v in o.values(): walk(v)
    elif isinstance(o, list): [walk(v) for v in o]
walk(json.load(open(KB + '/pages.json'))); own = set(re.findall(r'\bid="([^"]+)"', full)); body = re.sub(r'<script.*?</script>', '', full, flags=re.S); cache = {}; nl = 0
for i, a in sorted(set(re.findall(r'app\.notion\.com/p/([0-9a-zA-Z]+)(?:#([\w-]+))?"', full))):
    nl += 1
    if i not in ids: fail('NO PAGE', i, a); continue
    if ids[i] not in cache: cache[ids[i]] = open(ids[i] + '/index.html').read()
    if a and f'id="{a}"' not in cache[ids[i]]: fail('NO ANCHOR', ids[i].split('/')[-1], a)
for a in set(re.findall(r'(?:href="#|data-tab=")([\w-]+)"', body)):
    if a not in own: fail('NO TARGET HERE', a)
for x in interview.check(): fail('INTERVIEW', x)
print(f'{cnt} numbers in Reading, {ch} calculations, {nl} links, {len(interview.IV)} interview answers; problems {bad}')
print('numbers that rest on lessons 13 to 17:'); [print('  lesson', n, ', '.join(dict.fromkeys(new[n]))) for n in sorted(new)]
sys.exit(bool(bad))
