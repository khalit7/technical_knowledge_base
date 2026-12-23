"""Everything this page takes from the lessons, in one file: lessons.json. Rerun when a lesson changed: python3 -B src/mk_lessons.py, then build.sh and check_numbers.py.
Read from each lesson's built page: title, minutes, closing sentence, sections (anchor, number, heading), id (pages.json; null until the page has one: then the lesson is named without a link).
Kept from the last lessons.json: "quoted", the numbers this page takes from a section, written below. The run stops if one of them no longer stands in its section."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.abspath(H + '/../..'); KB = os.path.abspath(T + '/../..')
FOLDERS = '. linear_and_logistic_regression overfitting_and_honest_splits evaluation_metrics loss_functions classical_ml without_labels activation_functions normalisation_and_initialisation optimisers_and_learning_rate_schedulers regularisation debugging_training convolutional_networks sequence_models_pre_transformer contrastive_and_self_supervised_learning'.split()
NEEDS = {0: [], 1: [0], 2: [1], 3: [2], 4: [3], 5: [4], 6: [2], 7: [1], 8: [7], 9: [8], 10: [9, 2], 11: [10], 12: [8], 13: [8], 14: [4, 7]}      # the course plan's prerequisites inside the course
QUOTED = json.load(open(os.path.join(H, 'quoted.json')))      # "lesson#anchor": [numbers or short wordings that must stand in that section]
flat = lambda c: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<span class="vh">.*?</span>', '', re.sub(r'<(script|style)\b.*?</\1>', '', c, flags=re.S), flags=re.S)))).strip()
ids = {}
def walk(o):
    if isinstance(o, dict):
        i, p = o.get('notion_id') or o.get('id'), o.get('path')
        if i and p: ids[p.removeprefix('technical_knowledge_base/').rstrip('/')] = i.replace('-', '')
        for v in o.values(): walk(v)
    elif isinstance(o, list): [walk(v) for v in o]
walk(json.load(open(KB + '/pages.json')))
out, bad = {}, 0
for n, f in enumerate(FOLDERS):
    p = os.path.normpath(os.path.join(T, f)); h = open(p + '/index.html').read(); a = h.index('id="t-read"'); rest = re.search(r'<div class="tab" id="t-(?!read)', h[a:]); read = h[a:a + rest.start()]
    title = flat(re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S)[1]); t = flat(h[:a])[-1500:]; m = re.search(r'Reading: (?:about )?(\d+) min(?:, plus (\d+))?', t)
    sl = re.findall(r'<p class="[^"]*slogan[^"]*"[^>]*>(.*?)</p>', read, re.S)
    sec = {}
    for s in re.finditer(r'<section[^>]*id="([\w-]+)"[^>]*>\s*<h2[^>]*>\s*<span class="num">\s*(\d+)\.?\s*</span>(.*?)</h2>', read, re.S): sec[s[1]] = [int(s[2]), flat(s[3])]
    if not (sl and sec): sys.exit(f'lesson {n}: slogan or sections not found')
    out[str(n)] = dict(id=ids.get(os.path.relpath(p, KB)), folder=f, title=title, minutes=int(m[1]), extra=int(m[2] or 0), slogan=flat(sl[-1]), needs=NEEDS[n], sections=sec, quoted={})
    for key, want in QUOTED.items():
        if key.split('#')[0] != str(n): continue
        an = key.split('#')[1]; i = read.index(f'id="{an}"'); e = re.search(r'<section\b', read[i + 5:]); body = re.sub(r'(?<=\d),(?=\d{3})', '', flat(read[i - 9:i + 5 + e.start() if e else None])); svg = body.lower()
        out[str(n)]['quoted'][an] = want
        for w in (re.sub(r'(?<=\d),(?=\d{3})', '', w) for w in want):
            if not re.search(r'(?<![\d.])' + re.escape(w.lower()) + r'(?!\d|\.\d)', svg): bad += 1; print('NOT IN SECTION', key, w)
json.dump(out, open(os.path.join(H, 'lessons.json'), 'w'), indent=1, ensure_ascii=False)
print(len(out), 'lessons,', sum(len(v) for v in QUOTED.values()), 'quoted,', bad, 'missing; without an id:', [n for n in out if not out[n]['id']]); sys.exit(bool(bad))
