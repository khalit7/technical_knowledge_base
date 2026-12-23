"""Everything this page takes from the lessons, in one file: lessons.json. Rerun when a lesson changed: python3 -B src/mk_lessons.py, then build.sh and check_numbers.py (build.sh runs it too).
Read from each lesson's built page: title, minutes, closing sentence, sections (anchor, number, heading), id (pages.json; null until the page has one: then the lesson is named without a link).
A lesson whose page is not built yet (today: 15, "Warehouses and the lakehouse") is taken from the course's own list (../../src/world/world_draw.js) with minutes and sections null.
"quoted": what this page takes from a section, written in quoted.json as "lesson#anchor": [numbers or short wordings]. The run stops if one of them no longer stands in its section."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.abspath(H + '/../..'); KB = os.path.abspath(T + '/../..')
FOLDERS = '. sql_and_data_modelling sql_windows_and_writes data_modelling storage_engines_and_indexes query_planning_and_performance fixing_a_slow_query write_ahead_log lsm_trees transactions_and_concurrency row_versions_locks_and_vacuum running_postgres_in_production caching scaling_a_database analytics_columnar_and_lakehouse warehouses_and_the_lakehouse nosql_in_practice search_and_vector_databases'.split()
WORLD = {int(n): (t, s) for n, t, s in re.findall(r"\{n:(\d+),title:'([^']*)'.*?slogan:'([^']*)'", open(T + '/src/world/world_draw.js').read())}
QUOTED = json.load(open(os.path.join(H, 'quoted.json')))
plain = lambda w: re.sub(r'(?<=\d),(?=\d{3})', '', w)
def flat(c):
    c = re.sub(r'<span class="vh">.*?</span>', '', re.sub(r'<(script|style)\b.*?</\1>', '', c, flags=re.S), flags=re.S)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', c))).strip()
def section(h, an):
    i = h.index(f'id="{an}"'); e = re.search(r'<section\b|<div class="tab"', h[i + 5:]); return flat('<x ' + h[i:i + 5 + e.start() if e else None])
def stands(w, text): return bool(re.search(r'(?<![\d.])' + re.escape(plain(w).lower()) + r'(?!\d|\.\d)', plain(text).lower()))
if __name__ == '__main__':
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
        p = os.path.normpath(os.path.join(T, f)); i = ids.get(os.path.relpath(p, KB)); f = 'topic_databases' if f == '.' else f
        if not os.path.exists(p + '/index.html'): out[str(n)] = dict(id=None, folder=f, title=WORLD[n][0], minutes=None, extra=0, slogan=WORLD[n][1], sections={}, quoted={}); continue
        h = open(p + '/index.html').read(); a = h.index('id="t-read"'); read = h[a:a + re.search(r'<div class="tab" id="t-(?!read)', h[a:]).start()]
        m = re.search(r'Reading: (?:about )?(\d+) min(?:, plus (\d+))?', flat(h[:a])[-2500:])
        sl = re.findall(r'<p class="[^"]*slogan[^"]*"[^>]*>(.*?)</p>', read, re.S); sec = {}
        last = [None, '']
        for s in re.finditer(r'<section[^>]*id="([\w-]+)"[^>]*>\s*(?:<h2[^>]*>(.*?)</h2>)?', read, re.S):      # a section without an h2 of its own continues the one before
            if s[2] is not None:
                k = re.match(r'\s*<span class="num">\s*(\d+)\.?\s*</span>', s[2]); last = [int(k[1]) if k else None, flat(s[2][k.end():] if k else s[2])]
            sec[s[1]] = last
        if not sec or not m: sys.exit(f'lesson {n}: reading time or sections not found')
        out[str(n)] = dict(id=i, folder=f, title=flat(re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S)[1]), minutes=int(m[1]), extra=int(m[2] or 0), slogan=flat(sl[-1]) if sl else WORLD.get(n, ('', ''))[1], sections=sec, quoted={})
        for key, want in QUOTED.items():
            if key.split('#')[0] != str(n): continue
            an = key.split('#')[1]
            if an not in sec: bad += 1; print('NO SECTION', key); continue
            t = section(h, an); out[str(n)]['quoted'][an] = want
            for w in want:
                if not stands(w, t): bad += 1; print('NOT IN SECTION', key, w)
    miss = [k for k in QUOTED if not out[k.split('#')[0]]['sections']]
    if miss: bad += 1; print('QUOTED FROM A PAGE THAT IS NOT BUILT', miss)
    json.dump(out, open(os.path.join(H, 'lessons.json'), 'w'), indent=1, ensure_ascii=False)
    print(len(out), 'lessons,', sum(len(v) for v in QUOTED.values()), 'quoted,', bad, 'missing; without an id:', [n for n in out if not out[n]['id']], '; not built:', [n for n in out if not out[n]['sections']]); sys.exit(bool(bad))
