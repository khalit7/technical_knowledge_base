"""Turn the paper's three appendix tables (inputs/tables_html.json, extracted from the arXiv HTML by extract_paper.py) into
tables.json, the data of the tables tab, of the page's figures and of recompute.py.

  python3 mk_tables.py      (build.sh runs it first)

Each of Tables E.1, E.2 and E.3 prints two metrics side by side in four blocks; here every metric becomes its own table:
'cols' are the checkpoints, 'rows' the models, values kept with their printed precision as strings in 'cells' and as numbers
in 'v' (None for '--', an evaluation that was not run). 'run' and 'metric' name the series the figures read.
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
H = {t['id']: t for t in json.load(open(os.path.join(HERE, 'inputs', 'tables_html.json')))}
RUNS = {'A5.T1': ('sft', 'Table E.1', 'SFT run, 700B MoE, 87B tokens of agentic trajectories'),
        'A5.T2': ('cpt', 'Table E.2', 'continued pretraining, 12-layer 24.1B MoE, 162B tokens'),
        'A5.T3': ('scratch', 'Table E.3', 'from scratch, 12-layer 24.1B MoE, 162B tokens')}
MKEY = {'Training loss': 'train', 'Validation loss': 'val', 'Validation loss, sources of the repeated data': 'val',
        'Validation loss, other sources': 'val_other', 'Held-out loss': 'held', 'DeepSWE (%)': 'deepswe',
        'AutomationBench (%)': 'autob', 'Internal benchmark (%)': 'internal'}


def num(s):
    try:
        return float(s)
    except ValueError:
        return None


T = []
for tid, (run, name, what) in RUNS.items():
    rows = H[tid]['rows']
    head = rows[0][1:]
    half = len(head) // 2
    cols = head[:half]
    i = 1
    while i < len(rows):
        r = rows[i]
        if r[0] == '' and len(r) == 3:          # a block header: two metric names
            block = rows[i + 1:i + 6]
            for side, m in enumerate(r[1:]):
                body = [dict(cells=[b[0]] + b[1 + side * half:1 + (side + 1) * half], v=[None] + [num(c) for c in b[1 + side * half:1 + (side + 1) * half]]) for b in block]
                assert all(len(b['cells']) == half + 1 for b in body), (tid, m)
                T.append(dict(key='%s_%s' % (run, MKEY[m]), at=tid, run=run, metric=MKEY[m],
                              title='%s · %s (%s)' % (name, m, what), cols=['Model'] + cols, rows=body))
            i += 6
        else:
            i += 1
assert len(T) == 14, len(T)  # E.1: six metrics; E.2 and E.3: four each
json.dump(T, open(os.path.join(HERE, 'tables.json'), 'w'), indent=1, ensure_ascii=False)
print('tables', [(t['key'], len(t['rows'])) for t in T])
