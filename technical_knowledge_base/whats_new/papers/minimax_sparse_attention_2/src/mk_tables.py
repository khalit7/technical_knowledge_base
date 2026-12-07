"""Turn the paper's tables (inputs/tables_html.json, extracted from the arXiv HTML by extract_paper.py) and the printed labels
of Figure 13 (inputs/fig13_labels.json) into tables.json, the data of the tables tab and of recompute.py.

  python3 mk_tables.py      (build.sh runs it first)

Values keep the printed precision as strings in 'cells' and as numbers in 'v' (None for text). 'delta' says how the tab's
difference view works: 'cols' (each number against the table's reference column of the same row), 'rows' (each row against
the reference row) or None. Table numbers and anchors are the arXiv HTML's.
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
H = {t['id']: t for t in json.load(open(os.path.join(HERE, 'inputs', 'tables_html.json')))}
F13 = json.load(open(os.path.join(HERE, 'inputs', 'fig13_labels.json')))


def num(s):
    s = str(s).replace(',', '').replace('%', '').strip()
    try:
        return float(s)
    except ValueError:
        return None


def clean(s):
    s = re.sub(r'\$\s*m=(\d)\s*\$', r'm = \1', s)
    s = s.replace('$\\downarrow$', '').replace('$\\uparrow$', '').replace('( )', '').replace('$', '').replace('\\times', '×').replace('\\text{--}', '--')
    return re.sub(r'\s+', ' ', s).strip()


def bench(tid, cols, skip=1, cats=('General', 'Long-Context Retrieval', 'Long-Context PPL')):
    """Rows of a Category | Benchmark | values table, whose category cell spans rows."""
    out, cat = [], ''
    for r in H[tid]['rows'][skip:]:
        r = [clean(c) for c in r]
        if r[0].startswith(cats):
            cat = re.sub(r'\s*\(\s*\)', '', r[0]).replace('Long-Context PPL', 'Long-context perplexity (lower is better)').replace('Long-Context Retrieval', 'Long-context retrieval')
            r = r[1:]
        out.append(dict(grp=cat, cells=r, v=[None] + [num(c) for c in r[1:]]))
    assert all(len(x["cells"]) == cols for x in out), tid
    return out


def plain(tid, skip=1):
    return [dict(cells=[clean(c) for c in r], v=[None] + [num(c) for c in r[1:]]) for r in H[tid]['rows'][skip:]]


T = []
add = lambda key, at, title, cols, rows, note='', delta=None, ref=1: T.append(dict(key=key, at=at, title=title, cols=cols, rows=rows, note=note, delta=delta, ref=ref))
add('t1', 'S3.T1', 'Table 1 · Head dimension and intra-layer KV sharing (small ablation model, matched compute, parameters and cache: 512 numbers per token and layer)',
    ['Benchmark', 'dₕ 128, separate (64 Q, 2 KV)', 'dₕ 128, shared (64 Q, 4 shared)', 'dₕ 256, separate (32 Q, 1 KV)', 'dₕ 256, shared (32 Q, 2 shared)'],
    bench('S3.T1', 5, skip=2), 'Differences: shared against separate at the same head dimension.', 'pairs')
add('t2', 'S3.T2', 'Table 2 · VO-RoPE against the rotary-free value (small ablation model, 128 query heads, one shared 256-wide vector, 300B tokens)',
    ['Benchmark', 'VO-RoPE (dᵥ 256)', 'Rotary-free (dᵥ 192)'], bench('S3.T2', 3), 'Differences: rotary-free against VO-RoPE.', 'cols')
add('t3', 'S3.T3', 'Table 3 · Dropping the per-head normaliser: blocks kept and attention mass recalled (68-layer model, 128K prompts, 128 blocks per query)',
    ['Layer', 'Recall, with LSE (%)', 'Recall, raw Max-Max (%)', 'Blocks changed, all (%)', 'Changed, ranks 1--32 (%)', 'Changed, ranks 97--128 (%)'],
    plain('S3.T3', skip=2), 'Differences: raw Max-Max recall against recall with LSE (the change-rate columns are already differences).', 'recall')
add('t4', 'S3.T4', 'Table 4 · Exact per-head LSE against exp-free raw Max-Max (small ablation model, 32K context)',
    ['Benchmark', 'Exact LSE', 'Raw Max-Max'], bench('S3.T4', 3), 'Differences: raw Max-Max against exact LSE.', 'cols')
add('t5', 'S3.T5', 'Table 5 · Lookahead distance, training-free (large-scale model, no retraining)',
    ['Configuration', 'Agent-trajectory PPL (lower is better)', 'RULER-32K MK (%)', 'RULER-32K QA2 (%)', 'SWE-bench Verified (%)'],
    plain('S3.T5'), 'Differences: from the no-lookahead row.', 'rows')
r6 = H['S3.T6']['rows']
add('t6', 'S3.T6', 'Table 6 · Indexer share of prefill before key compression (large-scale model, 16K-token chunk)',
    ['History length', 'Indexer (ms)', 'Total prefill (ms)', 'Indexer share (%)'],
    [dict(cells=[r6[0][i]] + [r6[k][i] for k in (1, 2, 3)], v=[None] + [num(r6[k][i]) for k in (1, 2, 3)]) for i in range(1, len(r6[0]))],
    'Differences: from the 64K row.', 'rows')
add('t7', 'S3.T7', 'Table 7 · Training-free 4× Softmax Pool on RULER-24K (exact match %, 500 examples per task)',
    ['Method', 'CWE', 'FWE', 'MK', 'MQ', 'MV', 'QA1', 'QA2', 'VT'], plain('S3.T7'), 'Differences: Softmax Pool against the uncompressed baseline.', 'rows')
add('t8', 'A2.T8', 'Table 8 · Intra-layer against cross-layer KV sharing (small model, dₕ 256, 512 cached numbers per token and layer)',
    ['Benchmark', 'Separate KV', 'Shared KV', 'Layer Share', 'Layer Share + 1-SWA'], bench('A2.T8', 5), 'Differences: against separate-KV MQA.', 'cols')
add('t9', 'A3.T9', 'Table 9 · Exact LSE against the learned LSE estimator (small ablation model, 32K)',
    ['Benchmark', 'Exact LSE', 'Estimated LSE'], bench('A3.T9', 3), 'Differences: estimated against exact.', 'cols')
add('t10', 'A3.T10', 'Table 10 · Estimated LSE against raw Max-Max at inference (RULER-32K MK %, large checkpoints trained with the estimator)',
    ['Setting', 'Estimated LSE', 'Raw Max-Max'], plain('A3.T10'), 'Differences: raw Max-Max against estimated LSE.', 'cols')
r11 = []
for r in H['A6.T11']['rows'][1:]:
    m = re.match(r'(\d+)/(\d+) = ([\d.]+)%', r[2])
    r11.append(dict(cells=[clean(r[0]), clean(r[1]), m.group(1) + ' / ' + m.group(2), m.group(3)], v=[None, None, float(m.group(1)), float(m.group(3))]))
add('t11', 'A6.T11', 'Table 11 · Single-token-key NIAH at 128K with five indexer layers left uncompressed (800 prompts)',
    ['Configuration', 'Uncompressed layers', 'Correct', 'Accuracy (%)'], r11, 'Differences: from all layers compressed.', 'rows')
r12, ratio = [], ''
for r in H['A7.T12']['rows'][1:]:
    r = [clean(c) for c in r]
    if len(r) == 10: ratio = r[0]; r = r[1:]
    r12.append(dict(cells=[ratio, ] + r, v=[None, None] + [num(c) for c in r[1:]]))
add('t12', 'A7.T12', 'Table 12 · Training-free compression at 2×, 4×, 8×: AvgPool against K-means (32K holdout, 685 prompts)',
    ['Ratio', 'Method', 'MK', 'MQ', 'CWE', 'QA1', 'QA2', 'NQ', 'HotpotQA', 'Macro'], r12, 'Differences: from the uncompressed row.', 'rows')
add('t13', 'A7.T13', 'Table 13 · Training-free 4× compression on RULER-24K: K-means against Softmax Pool (exact match %)',
    ['Method', 'CWE', 'FWE', 'MK', 'MQ', 'MV', 'QA1', 'QA2', 'VT'], plain('A7.T13'), 'Differences: from the uncompressed indexer.', 'rows')
add('f13', 'S4.F13', 'Figure 13 · Sparse-attention kernel TFLOP/s relative to MSA (printed labels, read from figure)',
    ['Workload'] + F13['methods'],
    [dict(cells=[w['t']] + ['%.2f' % x if x != 1 else '1' for x in w['v']], v=[None] + w['v']) for w in F13['workloads']],
    'No difference view: the figure is already a ratio to MSA. GPU, sequence length and batch are not stated.', None)

json.dump(T, open(os.path.join(HERE, 'tables.json'), 'w'), indent=1, ensure_ascii=False)
print('tables', [(t['key'], len(t['rows'])) for t in T])
