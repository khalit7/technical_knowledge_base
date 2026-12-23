"""Build step: fills the lesson's parts. python3 expand.py part.html.. prints them with
  <!--sql:ID-->, <!--sql:ID:title-->   a query of queries.py, PostgreSQL's recorded answer (pg.json) and the button of the live box
  <!--table:NAME:col,col-->            a small table of the world (small.json)
  <!--rows:ID-->                       only the recorded answer of a query
  <!--frag:NAME-->                     a piece of a query, without an answer (pg.json, frag)
  <!--py:NAME-->                       NAME.py and its real output
  <!--role:KEY,KEY-->                  the read-only role and the errors it got
python3 expand.py --js part.html..     prints the data for the live boxes: window.SWQ = {ID: {sql, pg}}, only the queries on the page."""
import html, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); PG = json.load(open(HERE + '/pg.json')); SMALL = json.load(open(HERE + '/../../../src/world/small.json'))
KW = 'SELECT FROM WHERE AND OR NOT IN IS NULL AS JOIN LEFT ON GROUP BY HAVING ORDER LIMIT DESC DISTINCT EXISTS UPDATE SET DELETE INSERT INTO VALUES RETURNING OVER PARTITION NULLS LAST WITH RECURSIVE UNION ALL CONFLICT DO NOTHING BEGIN COMMIT ROLLBACK CREATE TABLE ROLE LOGIN GRANT TO ALTER PRIMARY KEY REFERENCES'.split(); esc = html.escape
PGONLY = {'one_statement': 'PostgreSQL only: SQLite does not allow a write inside WITH.'}
def hi(sql):
    def f(m):
        t = m.group(0); return f'<i>{t}</i>' if t.startswith('--') else t if t[0] == "'" else f'<b>{t}</b>'
    return re.sub(r"--[^\n]*|'(?:[^']|'')*'|\b(?:" + '|'.join(KW) + r')\b', f, esc(sql, quote=False))
rows_ = lambda n: '1 row' if n == 1 else f'{n} rows'
def say(st, sql=''):
    """PostgreSQL's status line, with plain words beside it."""
    w = st.split(); n = int(w[-1]) if w[-1].isdigit() else None
    t = {'INSERT': f'{rows_(n)} inserted' if n is not None else '', 'UPDATE': f'{rows_(n)} changed' if n is not None else '', 'DELETE': f'{rows_(n)} deleted' if n is not None else '', 'BEGIN': 'the transaction is open', 'ROLLBACK': 'everything since BEGIN is undone', 'COMMIT': 'the changes count', 'CREATE': 'the table exists, empty'}[w[0]]
    if 'DO UPDATE' in sql: t = f'{rows_(n)} inserted or updated'   # PostgreSQL reports both the same way
    return f'<code>{esc(st)}</code>: {t}'
def cell(v): return '<span class="null">NULL</span>' if v is None else esc(str(v))
def table(cols, rows):
    num = [any(isinstance(r[i], (int, float)) for r in rows) and all(r[i] is None or isinstance(r[i], (int, float)) for r in rows) for i in range(len(cols))]
    c = lambda i: ' class="n"' if num[i] else ''
    return '<div class="tw"><table class="sw-r"><thead><tr>' + ''.join(f'<th{c(i)}>{esc(x)}</th>' for i, x in enumerate(cols)) + '</tr></thead><tbody>' + ''.join('<tr>' + ''.join(f'<td{c(i)}>{cell(v)}</td>' for i, v in enumerate(r)) + '</tr>' for r in rows) + '</tbody></table></div>'
def answer(r):
    if 'error' in r: return f'<p class="sw-er">Error: <code>{esc(r["error"], quote=False)}</code></p>'
    if 'cols' in r: return (table(r['cols'], r['rows']) if r['rows'] else '') + f'<p class="sw-n">{"no rows" if not r["n"] else "1 row" if r["n"] == 1 else str(r["n"]) + " rows"}</p>'
    return f'<p class="sw-n">{say(r["status"], r["sql"])}</p>'
def sql(m):
    q = PG['q'][m.group(1)]; t = m.group(2)
    k = m.group(1); note = '<p class="sw-n sw-set">Runs after the CREATE TABLE above.</p>' if 'setup' in q else ''
    go = f'<p class="sw-n sw-set">{PGONLY[k]}</p><div class="sw-live"></div>' if k in PGONLY else '<button type="button" class="sw-go">Change it and run it here</button><div class="sw-live"></div>'
    return (f'<div class="sw-box" data-q="{k}">' + (f'<div class="sw-pt">{esc(t)}</div>' if t else '') + f'<pre class="sw-sql">{hi(q["sql"])}</pre>{note}<div class="sw-a"><div class="sw-h">PostgreSQL {PG["version"]} answers</div>' + ''.join(map(answer, q['pg'])) + f'</div>{go}</div>')
def rows(m):
    """<!--rows:ID--> only the recorded answer of a query, for a change that the text describes"""
    q = PG['q'][m.group(1)]; return f'<div class="sw-h">PostgreSQL {PG["version"]} answers</div>' + answer(q['pg'][-1])
def role(m):
    """<!--role:KEY,KEY--> statements sent as report_reader, with the recorded errors"""
    return '<div class="sw-box"><pre class="sw-sql">' + hi(PG['role']['setup']) + '</pre><div class="sw-a"><div class="sw-h">Then, logged in as report_reader</div>' + ''.join(f'<p class="sw-n"><code>{esc(PG["role"][k]["sql"])}</code></p><p class="sw-er">Error: <code>{esc(PG["role"][k]["answer"].split(" ", 1)[1])}</code></p>' for k in m.group(1).split(',')) + '</div></div>'
def small(m):
    T = SMALL['tables'][m.group(1)] if 'tables' in SMALL else SMALL[m.group(1)]; C = T['columns']; K = m.group(2).split(','); return f'<div class="sw-pt">{m.group(1)}</div>' + table(K, [[r[C.index(k)] for k in K] for r in T['rows']])
def py(m):
    f = m.group(1); return f'<pre class="sw-code">{esc(open(f"{HERE}/{f}.py").read().rstrip(), quote=False)}</pre><div class="sw-h">Output</div><pre class="sw-code sw-out">{esc(PG[f].rstrip(), quote=False)}</pre>'
if __name__ == '__main__':
    a = sys.argv[1:]; js = a[:1] == ['--js']; t = ''.join(open(f).read() for f in a[js:])
    if js: print('// written by lesson/expand.py from lesson/pg.json; do not edit by hand\nwindow.SWQ=' + json.dumps({k: PG['q'][k] for k in dict.fromkeys(re.findall(r'<!--sql:(\w+)', t))}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + ';\nwindow.STEPQ=' + json.dumps({k: {'cols': PG['q'][k]['pg'][-1]['cols'], 'rows': PG['q'][k]['pg'][-1]['rows']} for k in ('step1', 'step2', 'placed')}) + ';')
    else: print(re.sub(r'<!--frag:(\w+)-->', lambda m: f'<pre class="sw-sql sw-code">{hi(PG["frag"][m.group(1)])}</pre>', re.sub(r'<!--rows:(\w+)-->', rows, re.sub(r'<!--role:([\w,]+)-->', role, re.sub(r'<!--py:(\w+)-->', py, re.sub(r'<!--table:(\w+):([\w,]+)-->', small, re.sub(r'<!--sql:(\w+)(?::([^>]*?))?-->', sql, t)))))), end='')
