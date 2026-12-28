"""tables.json from the arXiv table extracts in inputs/ (written by extract_paper.py): every table of the paper, as printed.
Each table: id (arXiv anchor), name, caption, rows (lists of cells; a cell "text*n" spans n columns), and for the
tables tab which rows are headers. LaTeX in a cell is turned into plain text ($97.7\\pm 2.1$ -> 97.7 ± 2.1).
python3 mk_tables.py   (build.sh runs it)"""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
IDS = ['S3.T1', 'S6.T2', 'S8.T3', 'A1.T4', 'A3.T5', 'A4.T6', 'A5.T7', 'A5.T8', 'A6.T9', 'A6.T10', 'A6.T11',
       'A7.T12', 'A7.T13', 'A7.T14', 'A7.T15', 'A7.T16', 'A7.T17', 'A8.T18', 'A9.T19']


def clean(c):
    c = re.sub(r'\$([^$]*)\$', lambda m: m.group(1), c)
    for a, b in ((r'\pm', '±'), (r'\leq', '≤'), (r'\times', '×'), ('{,}', ','), ('\\', ''), ('{', ''), ('}', '')):
        c = c.replace(a, b)
    return ' '.join(c.split())


def load(tid):
    L = open(os.path.join(HERE, 'inputs', 'table_' + tid.replace('.', '_') + '.txt'), encoding='utf-8').read().split('\n')
    cap = L[1][len('Caption: '):]
    rows = [[clean(c) for c in l.split('\t')] for l in L[2:] if l.strip()]
    name = re.match(r'(Table \d+)', cap).group(1)
    return {'id': tid, 'name': name, 'caption': clean(cap[len(name) + 2:]), 'rows': rows}


if __name__ == '__main__':
    T = [load(t) for t in IDS]
    json.dump({'_doc': 'written by mk_tables.py from inputs/table_*.txt (arXiv HTML v1); do not edit by hand', 'tables': T},
              open(os.path.join(HERE, 'tables.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('tables', len(T))
