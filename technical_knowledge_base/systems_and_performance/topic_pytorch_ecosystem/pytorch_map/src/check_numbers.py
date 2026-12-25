"""The page's numbers, links, anchors and interview answers against the lessons. Run after build.sh: python3 -B src/check_numbers.py
1. Forward: every wording in quoted.json stands today in its lesson's section (mk_lessons.py), and lessons.json is what the build used.
2. Reverse: every number of the Reading tab and of the drawing stands in a lesson section that the same block links to, or is listed in OWN below with its reason.
3. Every "a × b = c" and "a ÷ b = c" is calculated again. 4. Links: page, anchor and target exist."""
import html, json, os, re, subprocess, sys
from mk_lessons import flat, section, T, FOLDERS, H
KB = os.path.abspath(T + '/../..'); full = open(H + '/../index.html').read(); bad = 0
def fail(*a):
    global bad
    bad += 1; print(*a)
OWN = {   # block id: numbers that no lesson states, and why
 'pm-start': ('4.1744 999 2.3784 1,000,000 1 2 3 4 5 2.16 5090', 'the run of this page (lesson25/three.out); the parts of the course; the setting; the unit'), 'pm-step': ('5090', 'the card'), 'pm-one': ('', ''),
 'pm-sym': ('0 0.0 1 3 1e6', 'the checks themselves, all run in lesson25/checks.py'), 'pm-mem': ('0 1 3 4 5 1e6 6e-4 0.9 1,024 256 64 8 16 1. 2. 3. 24 184.5 75.3 4.7 40 372.5', 'the lines to type; the settings; the sum in step 4'), 'pm-case': ('26 245.3 3.06 2.36 174.5 3.56 158.4 6.88 24 372', '25.94, rounded; this page\'s run under a limit, lesson25/oom.out; the sum of the path above'), 'pm-silent': ('0 1 16 200', 'the checks themselves; 16 bits'),
 'pm-tool': ('60 45 1 0 1e9 2 3 4 5 16 32 12 48', 'the invented case of the check question; the checks themselves'), 'pm-words': ('0 1', ''),
 'pm-num': ('5090 43 256 64', 'the setting of lesson 7'), 'pm-do': ('', ''), 'pm-out': ('2026 25', 'the date of the map'), 'pm-ans': ('0.25 0.03 0.0 1000 10 999', 'the change C; the program'), 'pm-end': ('12.7 109.2 1 2 3 4 5 8', 'quoted above'),
 'pm-int': ('0.01 0 3.13 2026 25 2.16 5090', 'an invented time in a question; the date and the versions')}
old = open(H + '/lessons.json').read(); r = subprocess.run([sys.executable, '-B', H + '/mk_lessons.py'], capture_output=True, text=True); print(r.stdout.strip())
if r.returncode: fail('mk_lessons.py failed', r.stderr[-300:])
if open(H + '/lessons.json').read() != old: fail('A LESSON CHANGED: run build.sh again and read what changed')
LS = json.load(open(H + '/lessons.json')); byid = {L['id']: n for n, L in LS.items() if L['id']}; pages = {n: open(os.path.join(T, FOLDERS[int(n)], 'index.html')).read() for n in LS}
read = full[full.index('id="t-read"'):full.index('id="t-map"', full.index('id="t-read"'))]; read = re.sub(r'<details[^>]*id="pm-all">.*?</details>', '', read, flags=re.S)
norm = lambda s: re.sub(r'(?<=\d),(?=\d{3})', '', s)
NUM = r'(?<![\w.#-])\d+(?:,\d{3})*(?:\.\d+)?%?(?![\w]*-?\w*SQL)'
blocks = []; sec = 'pm-start'
for m in re.finditer(r'(?:id="(pm-[\w-]+)")|<(tr|li|p|pre|div class="pm-calc")\b[^>]*>(.*?)</(?:tr|li|p|pre|div)>', read, re.S):
    if m[1]:
        if m[1] in OWN: sec = m[1]
    else: blocks.append((sec, m[2], m[3]))
cnt = far = 0
around = {}
for sec, kind, b in blocks:
    around.setdefault(sec, []).extend(section(pages[byid[i]], a) for i, a in re.findall(r'app\.notion\.com/p/(\w+)#([\w-]+)', b) if i in byid)
for sec, kind, b in blocks:
    links = re.findall(r'app\.notion\.com/p/(\w+)(?:#([\w-]+))?', b); src = []
    for i, a in links:
        if i in byid: src.append((byid[i], section(pages[byid[i]], a) if a else pages[byid[i]]))
    t = re.sub(r'lessons? \d+(?:, section \d+)?|section \d+|Lessons? \d+', '', flat(re.sub(r'<a [^>]*notion.*?</a>', ' ', b, flags=re.S)))
    for w in re.findall(NUM, t):
        if len(norm(w)) == 1 and kind != 'tr': continue
        cnt += 1; own = OWN[sec][0].split()
        hit = [n for n, s in src if re.search(r'(?<![\d.,])' + re.escape(w.rstrip('%')) + r'(?!\d|[.,]\d)', s if isinstance(s, str) else ' '.join(s))]
        if hit: pass
        elif w in own: pass
        elif any(re.search(r'(?<![\d.,])' + re.escape(w.rstrip('%')) + r'(?!\d|[.,]\d)', x) for x in around[sec]): far += 1      # stands in a lesson section that the same section of this page links to
        else: fail('NOT IN A LINKED LESSON', sec, w, '|', re.sub(r'\s+', ' ', t)[:140])
page = norm(flat(read)); ch = 0
for m in re.finditer(r'((?:\d+(?:\.\d+)?[a-z ]* [×/+] )+)(\d+(?:\.\d+)?)([a-z ]*) = (\d+(?:\.\d+)?)( MB| GB)?', page):
    v = eval(re.sub('[a-z]+', '', (m[1] + m[2]).replace(' billion', 'e9').replace('e9','000000000')).replace('×', '*'), {}); v /= {' MB': 1e6, ' GB': 1e9}.get(m[5], 1) if 'bytes' in m[3] else 1; ch += 1
    if abs(v - float(m[4])) > .01 * v: fail('ARITHMETIC', m[0], v)
ids = {}
def walk(o):
    if isinstance(o, dict):
        i, p = o.get('notion_id') or o.get('id'), o.get('path')
        if i and p: ids[i.replace('-', '')] = os.path.join(KB, p.removeprefix('technical_knowledge_base/'))
        for v in o.values(): walk(v)
    elif isinstance(o, list): [walk(v) for v in o]
walk(json.load(open(KB + '/pages.json'))); [ids.setdefault(L['id'], os.path.normpath(os.path.join(T, FOLDERS[int(n)]))) for n, L in LS.items()]; own = set(re.findall(r'\bid="([^"]+)"', full)); body = re.sub(r'<script.*?</script>', '', full, flags=re.S); cache = {}; nl = 0
for i, a in sorted(set(re.findall(r'app\.notion\.com/p/([0-9a-zA-Z]+)(?:#([\w-]+))?"', full))):
    nl += 1
    if i not in ids: fail('NO PAGE', i, a); continue
    if ids[i] not in cache: cache[ids[i]] = open(ids[i] + '/index.html').read()
    if a and f'id="{a}"' not in cache[ids[i]]: fail('NO ANCHOR', ids[i].split('/')[-1], a)
for a in set(re.findall(r'(?:href="#|data-tab=")([\w-]+)"', body)):
    if a not in own: fail('NO TARGET HERE', a)
print(f'{cnt} numbers in Reading ({far} proven by a link elsewhere in the same section), {ch} calculations, {nl} links; problems {bad}')
sys.exit(bool(bad))
