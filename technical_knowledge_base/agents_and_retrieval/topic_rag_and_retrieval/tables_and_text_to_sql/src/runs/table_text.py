"""Run 7: a small table as text. 60 tables for each size, cut from wren's 338 records that have a year; one lookup and one count for each; the same count by a query that the model writes."""
from common import *
import random
SIZES = (5, 10, 20, 40, 80, 160); COLS = ('study', 'journal', 'year', 'verdict')
def cases():
    R = run_sql('wren', 'SELECT v.study_id, s.journal, s.year, v.verdict FROM verdicts v JOIN studies s ON s.study_id=v.study_id WHERE s.year IS NOT NULL GROUP BY v.study_id ORDER BY v.study_id')[0]; g = random.Random(18); out = []
    for n in SIZES:
        for c in range(60):
            t = g.sample(R, n); y = g.randint(2006, 2013); s = g.choice(t); out.append({'n': n, 'rows': t, 'year': y, 'look': [f'In which year was study {s[0]} published?', s[2]], 'count': [f'How many studies in the table have the verdict SUPPORT and a year after {y}?', sum(r[3] == 'SUPPORT' and r[2] > y for r in t)]})
    return out
def md(t): return '| ' + ' | '.join(COLS) + ' |\n|' + '---|' * 4 + '\n' + '\n'.join('| ' + ' | '.join(map(str, r)) + ' |' for r in t)
def html(t): return '<table>\n<tr>' + ''.join(f'<th>{c}</th>' for c in COLS) + '</tr>\n' + '\n'.join('<tr>' + ''.join(f'<td>{v}</td>' for v in r) + '</tr>' for r in t) + '\n</table>'
def csv_(t): return ','.join(COLS) + '\n' + '\n'.join(','.join(map(str, r)) for r in t)
def lines(t): return '\n'.join('; '.join(f'{c}: {v}' for c, v in zip(COLS, r)) for r in t)
def p(tab, q): return f'{tab}\n\n{q} End with one line that has only "Answer: " and the value.'
DDL = "CREATE TABLE t (\n  study INTEGER PRIMARY KEY,\n  journal TEXT,\n  year INTEGER,\n  verdict TEXT  -- e.g. 'SUPPORT', 'NONE', 'CONTRADICT'\n);"
if __name__ == '__main__':
    C = cases(); out = {}
    for name, f in (('markdown', md), ('html', html), ('csv', csv_), ('lines', lines)):
        for k in ('look', 'count'):
            use = [i for i, c in enumerate(C) if name in ('markdown', 'html') or c['n'] == 40]; r = ask_all([p(f(C[i]['rows']), C[i][k][0]) for i in use], max_tokens=6000 if k == 'count' else 1500); out[f'{name} {k}'] = dict(zip(use, r)); print(name, k, np.mean([y['read'] for y in r]).round(), np.mean([y['written'] for y in r]).round(), flush=True)
    for k in ('look', 'count'): out[f'sql {k}'] = dict(enumerate(ask_all([sql_prompt(c[k][0].replace('in the table ', ''), DDL) for c in C])))
    save('table_text', {'cases': C, 'answers': out})
