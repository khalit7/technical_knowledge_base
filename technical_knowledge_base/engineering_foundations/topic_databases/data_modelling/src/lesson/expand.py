"""Build step: fills the lesson's parts. python3 expand.py part.html.. prints them with
  <!--sql:ID-->, <!--sql:ID:title-->   a query of queries.py, PostgreSQL's recorded answer (pg.json) and the button of the live box
  <!--table:NAME:col,col-->            a small table of the world (small.json)
  <!--rows:ID-->                       only the recorded answer of a query
  <!--setup:ID-->                      the tables that a query needs before it, as code
  <!--refuse-->                        four writes that a constraint refuses, with PostgreSQL's message
python3 expand.py --js part.html..     prints the data for the live boxes: window.DMQ = {ID: {sql, pg}}, only the queries on the page."""
import html, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); PG = json.load(open(HERE + '/pg.json')); SMALL = json.load(open(HERE + '/../../../src/world/small.json'))
KW = 'SELECT FROM WHERE AND OR NOT IN IS NULL AS JOIN LEFT ON GROUP BY HAVING ORDER LIMIT DESC DISTINCT EXISTS UPDATE SET DELETE INSERT INTO VALUES RETURNING OVER PARTITION NULLS LAST WITH RECURSIVE UNION ALL CONFLICT DO NOTHING BEGIN COMMIT ROLLBACK CREATE TABLE ROLE LOGIN GRANT TO ALTER PRIMARY KEY REFERENCES ADD COLUMN CONSTRAINT UNIQUE CHECK FOREIGN CASCADE DROP DEFAULT GENERATED ALWAYS IDENTITY EXCEPT CASE WHEN THEN ELSE END'.split(); esc = html.escape
PGONLY = {'identity': 'PostgreSQL only: SQLite has another way to number rows.', 'gap': 'PostgreSQL only.', 'cascade': 'PostgreSQL only: SQLite cannot replace a foreign key.', 'zones': 'PostgreSQL only: SQLite has no type for moments.', 'c_sender': 'PostgreSQL only: the page\'s SQLite cannot add a CHECK to a table that exists.'}
AFTER = {'move': 'Runs on the table everything, made new.', 'oskar_in': 'Runs on the table everything, made new.', 'lucia': 'Runs on the table everything, made new.', 'split_users': 'Runs on the table everything, made new.', 'guest_twice': 'Runs after the box above.', 'email_key': 'Runs after the two CREATE TABLE above.', 'gap': 'Runs after the box above.', 'c_sender': 'Runs after the INSERT above, so the misspelled row is in the table.'}
def hi(sql):
    def f(m):
        t = m.group(0); return f'<i>{t}</i>' if t.startswith('--') else t if t[0] == "'" else f'<b>{t}</b>'
    return re.sub(r"--[^\n]*|'(?:[^']|'')*'|\b(?:" + '|'.join(KW) + r')\b', f, esc(sql, quote=False))
rows_ = lambda n: '1 row' if n == 1 else f'{n} rows'
def say(st, sql=''):
    """PostgreSQL's status line, with plain words beside it."""
    w = st.split(); n = int(w[-1]) if w[-1].isdigit() else None
    t = {'INSERT': f'{rows_(n)} inserted' if n is not None else '', 'UPDATE': f'{rows_(n)} changed' if n is not None else '', 'DELETE': f'{rows_(n)} deleted' if n is not None else '', 'BEGIN': 'the transaction is open', 'ROLLBACK': 'everything since BEGIN is undone', 'COMMIT': 'the changes count', 'CREATE': 'the table exists, empty', 'ALTER': 'the table is changed', 'SELECT': f'{rows_(n)} stored in the new table' if n is not None else ''}[w[0]]
    if 'DO UPDATE' in sql: t = f'{rows_(n)} inserted or updated'   # PostgreSQL reports both the same way
    return f'<code>{esc(st)}</code>: {t}'
def cell(v): return '<span class="null">NULL</span>' if v is None else esc(str(v))
def table(cols, rows):
    num = [any(isinstance(r[i], (int, float)) for r in rows) and all(r[i] is None or isinstance(r[i], (int, float)) for r in rows) for i in range(len(cols))]
    c = lambda i: ' class="n"' if num[i] else ''
    return '<div class="tw"><table class="dm-r"><thead><tr>' + ''.join(f'<th{c(i)}>{esc(x)}</th>' for i, x in enumerate(cols)) + '</tr></thead><tbody>' + ''.join('<tr>' + ''.join(f'<td{c(i)}>{cell(v)}</td>' for i, v in enumerate(r)) + '</tr>' for r in rows) + '</tbody></table></div>'
def answer(r):
    if 'error' in r: return f'<p class="dm-er">Error: <code>{esc(r["error"], quote=False)}</code></p>'
    if 'cols' in r: return (table(r['cols'], r['rows']) if r['rows'] else '') + f'<p class="dm-n">{"no rows" if not r["n"] else "1 row" if r["n"] == 1 else str(r["n"]) + " rows"}</p>'
    return f'<p class="dm-n">{say(r["status"], r["sql"])}</p>'
def sql(m):
    q = PG['q'][m.group(1)]; t = m.group(2)
    k = m.group(1); note = '<p class="dm-n dm-set">' + AFTER[k] + '</p>' if 'setup' in q else ''
    go = f'<p class="dm-n dm-set">{PGONLY[k]}</p><div class="dm-live"></div>' if k in PGONLY else '<button type="button" class="dm-go">Change it and run it here</button><div class="dm-live"></div>'
    return (f'<div class="dm-box" data-q="{k}">' + (f'<div class="dm-pt">{esc(t)}</div>' if t else '') + f'<pre class="dm-sql">{hi(q["sql"])}</pre>{note}<div class="dm-a"><div class="dm-h">PostgreSQL {PG["version"]} answers</div>' + ''.join(map(answer, q['pg'])) + f'</div>{go}</div>')
def rows(m):
    """<!--rows:ID--> only the recorded answer of a query, for a change that the text describes"""
    q = PG['q'][m.group(1)]; return f'<div class="dm-h">PostgreSQL {PG["version"]} answers</div>' + answer(q['pg'][-1])
def setup(m): return f'<pre class="dm-code">{hi(PG["q"][m.group(1)]["setup"].strip())}</pre>'
def refuse(m):
    R = [('<b>NOT NULL</b>: the cell must have a value. Here <code>body</code> has none.', 'c_notnull'), ('<b>UNIQUE</b> (here on users.email, added for this test): no value twice. The table has an Emma with this address.', 'c_unique'), ('<b>CHECK</b>: a condition on the row, here <code>balance &gt;= 0</code> in credits. Karim has 90.', 'c_check'), ('<b>FOREIGN KEY</b>: the row that it points to must exist. There is no chat 99.', 'c_fk')]
    return '<div class="dm-box dm-ref">' + ''.join(f'<div><p>{t}</p><pre class="dm-code">{hi(PG["q"][k]["sql"])}</pre>{answer(PG["q"][k]["pg"][-1])}</div>' for t, k in R) + '</div>'
def small(m):
    T = SMALL['tables'][m.group(1)] if 'tables' in SMALL else SMALL[m.group(1)]; C = T['columns']; K = m.group(2).split(','); return f'<div class="dm-pt">{m.group(1)}</div>' + table(K, [[r[C.index(k)] for k in K] for r in T['rows']])
if __name__ == '__main__':
    a = sys.argv[1:]; js = a[:1] == ['--js']; t = ''.join(open(f).read() for f in a[js:])
    if js: print('// written by lesson/expand.py from lesson/pg.json; do not edit by hand\nwindow.DMQ=' + json.dumps({k: PG['q'][k] for k in dict.fromkeys(re.findall(r'<!--sql:(\w+)', t))}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + ';\nwindow.DMFILL=' + json.dumps(PG['fill']) + ';')
    else: print(re.sub(r'<!--refuse-->', refuse, re.sub(r'<!--setup:(\w+)-->', setup, re.sub(r'<!--rows:(\w+)-->', rows, re.sub(r'<!--table:(\w+):([\w,]+)-->', small, re.sub(r'<!--sql:(\w+)(?::([^>]*?))?-->', sql, t))))), end='')
