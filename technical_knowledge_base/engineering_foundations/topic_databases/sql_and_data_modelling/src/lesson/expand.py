"""Build step: fills the lesson's parts. python3 expand.py part.html.. prints them with
  <!--sql:ID-->, <!--sql:ID:title-->   a query of queries.py, PostgreSQL's recorded answer (pg.json) and the button of the live box
  <!--table:NAME:col,col-->            a small table of the world (small.json)
  <!--py-->                            from_python.py and its real output
python3 expand.py --js part.html..     prints the data for the live boxes: window.SQQ = {ID: {sql, pg}}, only the queries on the page."""
import html, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); PG = json.load(open(HERE + '/pg.json')); SMALL = json.load(open(HERE + '/../../../src/world/small.json'))
KW = 'SELECT FROM WHERE AND OR NOT IN IS NULL AS JOIN LEFT ON GROUP BY HAVING ORDER LIMIT DESC DISTINCT EXISTS UPDATE SET CROSS INSERT INTO VALUES'.split(); esc = html.escape
def hi(sql): return re.sub(r"'(?:[^']|'')*'|\b(?:" + '|'.join(KW) + r')\b', lambda m: m.group(0) if m.group(0)[0] == "'" else f'<b>{m.group(0)}</b>', esc(sql, quote=False))
def cell(v): return '<span class="null">NULL</span>' if v is None else esc(str(v))
def table(cols, rows):
    num = [any(isinstance(r[i], (int, float)) for r in rows) and all(r[i] is None or isinstance(r[i], (int, float)) for r in rows) for i in range(len(cols))]
    c = lambda i: ' class="n"' if num[i] else ''
    return '<div class="tw"><table class="sq-r"><thead><tr>' + ''.join(f'<th{c(i)}>{esc(x)}</th>' for i, x in enumerate(cols)) + '</tr></thead><tbody>' + ''.join('<tr>' + ''.join(f'<td{c(i)}>{cell(v)}</td>' for i, v in enumerate(r)) + '</tr>' for r in rows) + '</tbody></table></div>'
def answer(r):
    if 'error' in r: return f'<p class="sq-er">Error: <code>{esc(r["error"], quote=False)}</code></p>'
    if 'cols' in r: return (table(r['cols'], r['rows']) if r['rows'] else '') + f'<p class="sq-n">{"no rows" if not r["n"] else "1 row" if r["n"] == 1 else str(r["n"]) + " rows"}</p>'
    return f'<p class="sq-n">{esc(r["status"])}{": one row changed" if r["status"] == "UPDATE 1" else ""}</p>'
def sql(m):
    q = PG['q'][m.group(1)]; t = m.group(2)
    return (f'<div class="sq-box" data-q="{m.group(1)}">' + (f'<div class="sq-pt">{esc(t)}</div>' if t else '') + f'<pre class="sq-sql">{hi(q["sql"])}</pre><div class="sq-a"><div class="sq-h">PostgreSQL {PG["version"]} answers</div>' + ''.join(map(answer, q['pg'])) + '</div><button type="button" class="sq-go">Change it and run it here</button><div class="sq-live"></div></div>')
def small(m):
    T = SMALL['tables'][m.group(1)] if 'tables' in SMALL else SMALL[m.group(1)]; C = T['columns']; K = m.group(2).split(','); return f'<div class="sq-pt">{m.group(1)}</div>' + table(K, [[r[C.index(k)] for k in K] for r in T['rows']])
def py(_): return f'<pre class="sq-code">{esc(open(HERE + "/from_python.py").read().rstrip(), quote=False)}</pre><div class="sq-h">Output</div><pre class="sq-code sq-out">{esc(PG["from_python"].rstrip())}</pre>'
if __name__ == '__main__':
    a = sys.argv[1:]; js = a[:1] == ['--js']; t = ''.join(open(f).read() for f in a[js:])
    if js: print('// written by lesson/expand.py from lesson/pg.json; do not edit by hand\nwindow.SQQ=' + json.dumps({k: PG['q'][k] for k in dict.fromkeys(re.findall(r'<!--sql:(\w+)', t))}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + ';')
    else: print(re.sub(r'<!--py-->', py, re.sub(r'<!--table:(\w+):([\w,]+)-->', small, re.sub(r'<!--sql:(\w+)(?::([^>]*?))?-->', sql, t))), end='')
