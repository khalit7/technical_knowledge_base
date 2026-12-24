"""All counts of the page from the saved answers -> out/results.json. Needs the runs told, tables, repair, agree, wren, table_text, cancer, frontier in <BIG>/out."""
from common import *
from wren_questions import references
from wren_ask import records
R = {}; B = bird(); ids = [x['id'] for x in B]; dbs = [x['db'] for x in B]; D = dict(zip(ids, dbs)); G = gold('new'); GO = gold('old')
def runs(name, q):
    """queries -> [{id: (rows, error)}], kept in <BIG>/rows_<name>.json"""
    f = f'{BIG}/rows_{name}.json'
    if not os.path.exists(f): json.dump(dict(zip(q, run_many([(D[i], s) for i, s in q.items()]))), open(f, 'w'))
    x = json.load(open(f)); return {int(k): (clean(v[0]), v[1]) for k, v in x.items()}
def score(name, texts, g=G):
    r = runs(name, {i: sql_of(texts[str(i)]) for i in ids if str(i) in texts}); return {i: dict(ok=same(a, g[i]['rows']), loose=same(a, g[i]['rows']) or close(a, g[i]['rows']), err=e, empty=a == [], null=bool(a) and all(v is None for x in a for v in x), rows=None if a is None else a[:5], n=None if a is None else len(a)) for i, (a, e) in r.items()}
def line(s): v = list(s.values()); return dict(n=len(v), right=sum(x['ok'] for x in v), loose=sum(x['loose'] for x in v), error=sum(bool(x['err']) for x in v), empty=sum(x['empty'] for x in v))
def diff(a, b, k='ok'):
    d = [a[i][k] - b[i][k] for i in ids if i in a and i in b]; g = [D[i] for i in ids if i in a and i in b]; return {'question': rng(d), 'database': rng(d, g), 'won': sum(x > 0 for x in d), 'lost': sum(x < 0 for x in d)}
def part(f):
    try: f()
    except FileNotFoundError as e: print('--- missing', e)
S = {}; S_ = S
def told():
    t = load('told')
    for a in ('none', 'schema', 'values', 'note', 'both', 'described'): S[a] = score('told_' + a, {k: v['text'] for k, v in t[a].items()})
    S['both_old'] = score('told_both_old', {k: v['text'] for k, v in t['both_old'].items()}, GO)
    R['told'] = {a: dict(line(s), tokens=round(np.mean([v['read'] for v in t[a].values()]))) for a, s in S.items()}
    R['told diff'] = {f'{a} - {b}': {k: diff(S[a], S[b], k) for k in ('ok', 'loose')} for a, b in (('values', 'schema'), ('note', 'schema'), ('both', 'schema'), ('both', 'note'), ('both', 'values'), ('described', 'both'), ('schema', 'none'))}
    R['same prompt, old and new questions'] = diff(S['both'], S['both_old']); s = S['both']; R['answers of both against the old references'] = sum(same(clean(json.load(open(f'{BIG}/rows_told_both.json'))[str(i)][0]), GO[i]['rows']) for i in ids)
    R['ran, of both'] = dict(ran=sum(not x['err'] for x in s.values()), right=sum(x['ok'] for x in s.values()), empty_right=sum(x['ok'] for x in s.values() if x['empty']), null=sum(x['null'] for x in s.values()), null_right=sum(x['ok'] for x in s.values() if x['null']))
    R['errors of both'] = collections.Counter(re.sub(r':.*', '', x['err']) for x in s.values() if x['err']).most_common(8); json.dump({i: v for i, v in s.items()}, open(BIG + '/both_scored.json', 'w'))
def tab():
    t = load('tables'); K = json.load(open(OUT + '/tables_rank.json')); sc = {a: score('tables_' + a, {k: v['text'] for k, v in t[a].items()}) for a in t}; R['tables'] = {a: dict(line(s), tokens=round(np.mean([v['read'] for v in t[a].values()]))) for a, s in sc.items()}
    for a in ('top3', 'top5', 'top10', 'top20'):
        have = {i: set(K['rank'][str(i)]['need']) <= set(K['rank'][str(i)]['bge'][:int(a[3:])]) for i in ids}; R['tables'][a].update(all_there=sum(have.values()), right_there=sum(sc[a][i]['ok'] for i in ids if have[i]), right_missing=sum(sc[a][i]['ok'] for i in ids if not have[i]), loose_missing=sum(sc[a][i]['loose'] for i in ids if not have[i]))
    R['tables diff'] = {f'{a} - {b}': {k: diff(sc[a], sc[b], k) for k in ('ok', 'loose')} for a, b in (('top5', 'all'), ('top10', 'all'), ('top20', 'all'), ('own', 'all'), ('top10', 'own'), ('top5', 'own'), ('top10', 'top5'), ('top5', 'top3'), ('top10', 'top3'), ('top10', 'top20'), ('needed', 'own'))}; S.update({'t_' + a: s for a, s in sc.items()})
    from bird_tables import shown
    miss = []
    for i in ids:
        lack = set(K['rank'][str(i)]['need']) - set(K['rank'][str(i)]['bge'][:5])
        if lack and sc['top5'][i]['ok']: n = [K['pool'][m][1] for m in lack]; q = sql_of(t['top5'][str(i)]['text']); see = shown(K['rank'][str(i)]['bge'][:5], K['pool']); w = lambda x, y: re.search(rf'\b{re.escape(x)}\b', y, re.I); miss.append((any(w(x, q) for x in n), any(w(x, see) for x in n if w(x, q))))
    R['right without a needed table'] = dict(n=len(miss), used_it_unseen=sum(a for a, _ in miss), name_in_the_shown_tables=sum(b for _, b in miss))
    P = [p[0] for p in K['pool']]; R['tables']['first table from the right database'] = sum(P[K['rank'][str(i)]['bge'][0]] == D[i] for i in ids)
def again():
    h = load('repair'); b = S['both']; out = {}
    for m in h:
        last = {k: v[-1] for k, v in h[m].items()}; ch = {k: {'text': '```sql\n' + v['sql'] + '\n```'} for k, v in last.items()}; s = score('repair_' + m, {k: v['text'] for k, v in ch.items()}); out[m] = dict(line(s), errors_by_try=[sum(len(v) > t and bool(v[t]['error']) for v in h[m].values()) for t in range(4)], repaired=sum(bool(b[i]['err']) and not s[i]['err'] for i in ids), repaired_right=sum(bool(b[i]['err']) and s[i]['ok'] for i in ids)); S['repair_' + m] = s
    R['repair by try'] = []
    for n in range(4): q = {i: h['message'][str(i)][min(n, len(h['message'][str(i)]) - 1)] for i in ids}; R['repair by try'].append(sum(same(clean(a), G[i]['rows']) for i, (a, e) in zip(q, run_many([(D[i], v['sql']) for i, v in q.items()]))))
    R['repair'] = out; R['repair diff'] = {'message - first': diff(S['repair_message'], b), 'message - blind': diff(S['repair_message'], S['repair_blind'])}
def agree():
    a = load('agree'); r = [runs(f'agree{n}', {i: sql_of(x[str(i)]) for i in ids}) for n, x in enumerate(a)]; g = runs('told_both', {}); t = collections.defaultdict(lambda: [0, 0, 0]); votes = {}
    for i in ids:
        same_ = 0 if g[i][0] is None else sum(same(g[i][0], x[i][0]) for x in r); t[same_][0] += 1; t[same_][1] += S['both'][i]['ok']; t[same_][2] += S['both'][i]['loose']
        c = [x[i][0] for x in r if x[i][0] is not None] + ([g[i][0]] if g[i][0] is not None else []); w = [sum(same(p, q) for q in c) for p in c]; votes[i] = dict(ok=bool(c) and same(c[int(np.argmax(w))], G[i]['rows']))
    ran = collections.defaultdict(lambda: [0, 0])
    for i in ids:
        if g[i][1] is None: k = sum(same(g[i][0], x[i][0]) for x in r); ran[k][0] += 1; ran[k][1] += S['both'][i]['ok']
    R['agree, queries that ran'] = {k: ran[k] for k in sorted(ran)}; R['agree'] = {k: t[k] for k in sorted(t)}; R['vote'] = dict(right=sum(v['ok'] for v in votes.values()), diff=diff(votes, S['both']))
def val(s):
    m = re.findall(r'Answer:\s*\**\s*(.+?)\**\s*$', s, re.M | re.I); return m[-1].strip().strip('".*') if m else None
def eq(a, g):
    if a is None: return False
    a = str(a).strip()
    if isinstance(g, (int, float)):
        m = re.fullmatch(r'(?:claim |study )?(-?[\d,]*\.?\d+)\s*%?', a, re.I); return bool(m) and abs(float(m[1].replace(',', '')) - g) < .51 * 10 ** -(len(m[1].split('.')[1]) if '.' in m[1] else 0) if isinstance(g, float) else bool(m) and float(m[1].replace(',', '')) == g
    return a.lower() == str(g).lower()
def wren():
    w = load('wren'); Q = references(); out = {}; rows = {}
    for a, l in w.items():
        if a in ('words', 'story_abstracts'): continue
        ok = []; got = []
        for x, y in zip(Q, l):
            if a.startswith('sql'):
                r, e = run_sql('wren', sql_of(y['text'])); v = r[0][0] if r and len(r[0]) == 1 else (r[0] if r else e); good = bool(r) and len(r) == 1 and any(eq(c, x['answer']) if not isinstance(c, float) else abs(c - float(x['answer'])) < .006 for c in r[0] if not isinstance(x['answer'], str) or isinstance(c, str))
            else: v = val(y['text']); good = eq(v, x['answer'])
            ok.append(good); got.append(v)
        rows[a] = got; out[a] = dict(right=sum(ok), look=sum(o for o, x in zip(ok, Q) if x['kind'] == 'look'), rest=sum(o for o, x in zip(ok, Q) if x['kind'] != 'look'), tokens=round(np.mean([y['read'] for y in l])), story=got[0]); out[a]['ok'] = [int(o) for o in ok]
    R['wren'] = out; R['wren of'] = dict(look=sum(x['kind'] == 'look' for x in Q), rest=sum(x['kind'] != 'look' for x in Q)); json.dump({'questions': Q, 'got': rows, 'sql': {a: [sql_of(y['text']) for y in l] for a, l in w.items() if a.startswith('sql')}}, open(BIG + '/wren_scored.json', 'w'), indent=0, default=str)
    R['note on wren'] = dict(diff=rng([a - b for a, b in zip(out['sql_both']['ok'], out['sql_values']['ok'])]), before_2000={a: str(rows[a][7]) for a in ('sql_values', 'sql_both')}, more_supported={a: str(rows[a][25]) for a in ('sql_values', 'sql_both')})
    R['wren diff'] = {'sql_values - top10, rest': rng([a - b for a, b, x in zip(out['sql_values']['ok'], out['top10']['ok'], Q) if x['kind'] != 'look']), 'sql_both - top10, rest': rng([a - b for a, b, x in zip(out['sql_both']['ok'], out['top10']['ok'], Q) if x['kind'] != 'look']), 'sql_both - all, rest': rng([a - b for a, b, x in zip(out['sql_both']['ok'], out['all']['ok'], Q) if x['kind'] != 'look'])}
def small():
    t = load('table_text'); C = t['cases']; out = {}
    import table_text as T
    for a, l in t['answers'].items():
        k = a.split()[1]; o = collections.defaultdict(list)
        for i, y in l.items():
            c = C[int(i)]
            if a.startswith('sql'):
                con = sqlite3.connect(':memory:'); con.execute(T.DDL); con.executemany('INSERT INTO t VALUES (?,?,?,?)', c['rows'])
                try: r = con.execute(sql_of(y['text'])).fetchall(); v = r[0][0] if r else None
                except Exception as e: v = None
            else: v = val(y['text'])
            o[c['n']].append((eq(v, c[k][1]), y['read'], abs(float(v) - c[k][1]) if k == 'count' and re.fullmatch(r'\d+', str(v)) else None))
        out[a] = {n: dict(right=sum(x[0] for x in v), of=len(v), tokens=round(np.mean([x[1] for x in v])), off=[x[2] for x in v]) for n, v in sorted(o.items())}
    for a in out: 
        for n in out[a]: f = [x for x in out[a][n].pop('off') if x is not None]; out[a][n]['mean off'] = round(float(np.mean(f)), 1) if f else None
    R['small tables'] = out
def cancer():
    c = load('cancer'); h = set(json.load(open(HERE + '/cancer_hand.json'))); y = {i for i, _, a in c if a.lower().startswith('yes')}; like = {i for i, t, _ in c if 'cancer' in t.lower()}
    R['cancer'] = dict(claims=len(c), hand=sorted(h), like=sorted(like), like_right=len(like & h), wren=sorted(y), wren_right=len(y & h), wren_missed=sorted(h - y), wren_extra=sorted(y - h))
def more():
    import table_text as T
    x = load('extra_wren'); Q = references(); ok = [eq(val(y['text']), q['answer']) for y, q in zip(x['all_long'], Q)]; R['all records, longer answers'] = dict(look=sum(o for o, q in zip(ok, Q) if q['kind'] == 'look'), rest=sum(o for o, q in zip(ok, Q) if q['kind'] != 'look'), story=val(x['all_long'][0]['text']), cut=sum(y['finish'] != 'stop' for y in x['all_long'])); R['story'] = x['story']; R['story repair'] = x['story_repair']
    c = json.load(open(BIG + '/out/extra_claude.json')); R['claude reads all records'] = {k: [v[1], val(v[2])] for k, v in c.items()}
    C = T.cases(); t = load('extra_table'); out = {}
    for a, l in t.items():
        o = collections.defaultdict(list)
        for i, y in l.items(): o[C[int(i)]['n']].append((eq(val(y['text']), C[int(i)]['count'][1]), y['finish'] != 'stop'))
        out[a] = {n: dict(right=sum(v[0] for v in z), of=len(z), cut=sum(v[1] for v in z)) for n, z in sorted(o.items())}
    R['small tables, rows first'] = out; b = load('table_text')['answers']; dd = {}
    for n in T.SIZES:
        for k in ('look', 'count'): d = [eq(val(b['html ' + k][i]['text']), C[int(i)][k][1]) - eq(val(b['markdown ' + k][i]['text']), C[int(i)][k][1]) for i in b['html ' + k] if C[int(i)]['n'] == n]; dd[f'{k} {n}'] = rng(d)
    d = [eq(val(b['html look'][i]['text']), C[int(i)]['look'][1]) - eq(val(b['markdown look'][i]['text']), C[int(i)]['look'][1]) for i in b['html look']]; dd['look, all sizes'] = rng(d); d = [eq(val(b['html count'][i]['text']), C[int(i)]['count'][1]) - eq(val(b['markdown count'][i]['text']), C[int(i)]['count'][1]) for i in b['html count']]; dd['count, all sizes'] = rng(d); R['html - markdown'] = dd
def story():
    S = json.load(open(OUT + '/wren_search.json')); f = S['found'][0]; rows = run_sql('wren', "SELECT v.verdict='CONTRADICT' AND s.year>2010 FROM verdicts v JOIN studies s ON s.study_id=v.study_id ORDER BY v.claim_id, v.study_id")[0]; rel = [i for i, (x,) in enumerate(rows) if x]; R['records'] = dict(relevant=rel, first50=f[:50], relevant_by_reading_the_lines=sum('Verdict: CONTRADICT.' in t and bool(m := re.search(r', (\d{4})\. Verdict: ', t)) and int(m[1]) > 2010 for t in S['records']), without_the_join_to_claims=run_sql('wren', "SELECT COUNT(DISTINCT v.claim_id) FROM verdicts v JOIN studies s ON v.study_id = s.study_id WHERE v.verdict = 'CONTRADICT' AND s.year > 2010")[0][0][0], verdicts_without_a_claim=run_sql('wren', 'SELECT COUNT(*) FROM verdicts WHERE claim_id NOT IN (SELECT claim_id FROM claims)')[0][0][0], relevant_in={k: len(set(rel) & set(f[:k])) for k in (3, 10, 50, 100)})
    K = json.load(open(OUT + '/tables_rank.json')); P = [p[0] for p in K['pool']]; hit = [i for i in ids if P[K['rank'][str(i)]['bge'][0]] == D[i]]; s = S_['t_own'] if 't_own' in S_ else {}; plan = {i: dict(ok=s[i]['ok'] and i in hit) for i in ids}; R['database of the first table, shown whole'] = dict(minus_top10=diff(plan, S_['t_top10']), lacking_at_5_right_with_own=sum(s[i]['ok'] for i in ids if not set(K['rank'][str(i)]['need']) <= set(K['rank'][str(i)]['bge'][:5])), first_table_right=len(hit), right=sum(s[i]['ok'] for i in hit))
def front():
    f = load('frontier'); s = score('frontier', {k: v['text'] for k, v in f['bird'].items()}); w = {i: S['both'][i] for i in s}; R['frontier'] = dict(claude=line(s), wren=line(w), diff={k: diff(s, w, k) for k in ('ok', 'loose')}); S['frontier'] = s
    Q = references(); ok = []; bad = []
    for x in Q:
        r, e = run_sql('wren', sql_of(f['wren'][str(x['id'])]['text'])); g = bool(r) and len(r) == 1 and any(eq(c, x['answer']) if not isinstance(c, float) else abs(c - float(x['answer'])) < .006 for c in r[0]); ok.append(g); g or bad.append((x['id'], x['answer'], (r or e)[:3], sql_of(f['wren'][str(x['id'])]['text'])))
    R['frontier']['wren_db'] = dict(right=sum(ok), wrong=bad)
def files():
    from wren_ask import STORY
    open(OUT + '/prompt.txt', 'w').write(sql_prompt(STORY, schema('wren', values=True)) + '\n'); C = dict((i, t) for i, t, _ in load('cancer')); json.dump([[i, C[i]] for i in json.load(open(HERE + '/cancer_hand.json'))], open(OUT + '/cancer_claims.json', 'w'), indent=0)
if __name__ == '__main__':
    for f in (told, tab, again, agree, wren, small, cancer, front, more, story, files): part(f)
    json.dump(R, open(OUT + '/results.json', 'w'), indent=1, default=str); print(json.dumps(R, default=str, indent=None, separators=(',', ':')).replace('],"', '],\n"').replace('},"', '},\n"')[:14000])
