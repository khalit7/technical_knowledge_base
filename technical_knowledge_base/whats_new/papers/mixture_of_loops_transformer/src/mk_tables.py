"""Transcribe the tables that carry the paper's argument from the LaTeX source (inputs/tables_tex.txt) into tables.json.

  python3 mk_tables.py      (build.sh runs it first)

Values keep the printed precision as strings in 'cells' and as numbers in 'v'. Table numbers are the PDF's.
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = open(os.path.join(HERE, 'inputs', 'tables_tex.txt'), encoding='utf-8').read()


def block(label):
    i = TEX.index('\\label{%s}' % label)
    a = TEX.rfind('\\begin{table}', 0, i); b = TEX.index('\\end{table}', i)
    return TEX[a:b]


def clean(c):
    c = re.sub(r'\\textbf\{([^{}]*)\}', r'\1', c); c = re.sub(r'\\bm\{([^{}]*)\}', r'\1', c)
    c = re.sub(r'\\times\s*10\^\{(\d+)\}', r' × 10^\1', c)
    c = c.replace('$', '').replace('\\times', '×').replace('\\%', '%').replace('{,}', ',').strip()
    return re.sub(r'\s+', ' ', c)


def rows(label):
    b = block(label); out = []
    for line in b.split('\n'):
        line = line.split('%')[0] if not '\\%' in line else re.sub(r'(?<!\\)%.*$', '', line)
        if '&' not in line or '\\multicolumn' in line or 'toprule' in line: continue
        if not line.rstrip().endswith('\\\\'): continue
        cells = [clean(c) for c in line.rstrip()[:-2].split('&')]
        out.append(cells)
    return out


def num(s):
    s = s.replace(',', '').replace('×', '').replace('x', '').replace('%', '').replace('+', '').replace('B', '').replace('\u2212', '-')
    try: return float(s)
    except ValueError: return None


def table(key, label, title, cols, note='', groups=None):
    R = [r for r in rows(label) if r[0] not in ('Method', '', 'Quantity', 'Domain')]
    return dict(key=key, title=title, cols=cols, note=note, groups=groups or [],
                rows=[dict(cells=r, v=[num(c) for c in r]) for r in R if len(r) == len(cols) and (key == 't11' or sum(num(c) is not None for c in r[1:]) >= 2)])


T = []
# Table 2: 32 S-size ablations; group headers are \multicolumn lines, so tag rows by method id
t2 = table('t2', 'tab:components', 'Table 2 · Component ablations, S-size (about 113M), 3B FineWeb tokens, one seed',
           ['ID', 'Loops', 'Feedback', 'Depth source', 'Placement', 'Decoder KV', 'ΔParams (M)', 'ΔFLOPs (%)', 'CE', 'Step (ms)'])
fam = lambda i: 'OLMo3' if i <= 2 else 'MoLT-R' if i <= 6 else 'MoLT-KV' if i <= 14 else 'U-MoLT'
for r in t2['rows']:
    r['id'] = int(r['cells'][0].strip('()')); r['fam'] = fam(r['id'])
T.append(t2)
b3 = block('tab:loop_loss_weights'); ce = re.findall(r'(\d\.\d{3})', b3.split('\\midrule')[1])
T.append(dict(key='t3', title='Table 3 · Loop-loss weights (loop 1 : loop 2), S-size U-MoLT, method (26) recipe', cols=['Weights', 'Loop 1 CE', 'Loop 2 CE'], note='', groups=[],
              rows=[dict(cells=[w, ce[2 * i], ce[2 * i + 1]], v=[None, float(ce[2 * i]), float(ce[2 * i + 1])]) for i, w in enumerate(['1:1', '1:2', '1:4'])]))
acc_cols = ['Model', 'PIQA', 'HellaSwag', 'WinoGrande', 'OpenBookQA', 'BoolQ', 'SciQ', 'ARC-E', 'ARC-C', 'COPA', 'MMLU', 'Avg.']
t4 = table('t4', 'tab:last10_accuracy', 'Table 4 · Downstream accuracy (%) after 400B tokens, final checkpoint, one run per model', acc_cols)
ppl_cols = ['Model', 'C4', 'ICE', 'M2D2-S2ORC', 'Pile', 'WikiText-103', 'Books', 'CC', 'peS2o', 'Reddit', 'Stack', 'Avg.']
t5 = table('t5', 'tab:last10_ppl', 'Table 5 · Validation perplexity after 400B tokens (lower is better)', ppl_cols)
for t in (t4, t5):
    scales = ['700M dense'] * 3 + ['1.5B dense'] * 2 + ['3B MoE (660M active)'] * 2
    for r, s in zip(t['rows'], scales): r['scale'] = s
T += [t4, t5]
T.append(table('t6', 'tab:decoding_quality_latency', 'Table 6 · Same checkpoint, four decoding schedules: CE on 7,168 continuation targets and total time (one H20, batch 1)',
               ['Model', 'Schedule', 'CE', 'PPL', 'ΔCE', 'ΔPPL', 'Total (s)']))
T.append(table('t7', 'tab:decoding_phase_latency', 'Table 7 · Prefill and 64 decoding steps, seconds (S-size, one H20, BF16, batch 1)',
               ['Model', 'Schedule', 'Prefill 128', 'Decode 128', 'Total 128', 'Prefill 4,096', 'Decode 4,096', 'Total 4,096']))
T.append(table('t8', 'tab:qwen_ct', 'Table 8 · Qwen3.5-0.8B-Base, 100B tokens of continued pretraining: validation CE per domain',
               ['Model', 'C4', 'ICE', 'M2D2-S2ORC', 'Pile', 'WikiText-103', 'Books', 'CC', 'peS2o', 'Reddit', 'Stack', 'Wiki', 'Avg.']))
T.append(table('t10', 'tab:large_domains', 'Table 10 · 700M, 400B tokens, separate data split: CE per domain and where U-MoLT matches OLMo3\'s final CE',
               ['Domain', 'OLMo3 CE', 'U-MoLT CE', 'ΔCE', 'ΔPPL', 'Match tokens (B)', 'Speedup']))
T.append(table('t11', 'tab:large_cost_summary', 'Table 11 · 700M, 400B tokens: configuration and training cost',
               ['Quantity', 'OLMo3', 'U-MoLT', 'Ratio or Δ']))
json.dump(T, open(os.path.join(HERE, 'tables.json'), 'w'), indent=0, ensure_ascii=False)
if __name__ == '__main__':
    for t in T: print(t['key'], len(t['rows']), 'rows')
