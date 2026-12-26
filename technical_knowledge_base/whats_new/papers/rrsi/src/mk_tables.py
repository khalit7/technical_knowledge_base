"""Parse the paper's tables from inputs/tables_v3.txt (extract_paper.py's text of the arXiv HTML v3) into tables.json,
keeping the printed strings, and add the figure values decoded by decode_figs.py (inputs/figs.json).
usage: python3 mk_tables.py"""
import json, re

blocks = {}
for b in open('inputs/tables_v3.txt', encoding='utf-8').read().split('=== ')[1:]:
    head, body = b.split('\n', 1)
    blocks[head.split()[0]] = [x.strip() for x in body.split('\n') if x.strip()]


def rows(lines, start, ncols, stop):
    """Group the flat cell list into rows of ncols starting at the first cell equal to start."""
    i = lines.index(start); out = []
    while i < len(lines) and not lines[i].startswith(stop):
        out.append(lines[i:i + ncols]); i += ncols
    return out


clean = lambda s: re.sub(r'\s*\(.*?et al\.,? \d{4}[ab]?\)', '', s).replace('$H_{0}$', 'H0').replace('$\\Delta$', 'Δ').strip()
T = {}
L = blocks['S4.T1']
T['t1'] = {'cap': 'Table 1: comparison with prior harness evolution methods on agentic workspace tasks (Harvey LAB evolve and ID held-out are in distribution; JobBench, GDPval, APEX-Agents out of distribution).',
           'at': 'S4.T1', 'cols': ['Harvey LAB (Evolve)', 'Harvey LAB (ID Held-out)', 'JobBench', 'GDPval', 'APEX-Agents'],
           'rows': [[clean(r[0])] + r[1:] for r in rows(L, '$H_{0}$ (no evolution)', 6, 'Table')]}
L = blocks['S4.T2']
T['t2'] = {'cap': 'Table 2: ablation of the regularizers on agentic workspace tasks; OOD Avg. is the mean over JobBench, GDPval and APEX-Agents; tokens per trial in millions.',
           'at': 'S4.T2', 'cols': ['Harvey LAB (Evolve)', 'Harvey LAB (ID Held-out)', 'OOD Avg.', 'Tokens/trial (m)'],
           'rows': [[clean(r[0])] + r[1:] for r in rows(L, '$H_{0}$ (no evolution)', 5, 'Table')]}
L = blocks['S4.T3']
i = L.index('Claude Opus 4.8')
T['t3'] = {'cap': 'Table 3: policy robustness in the coding domain; evolution run independently with each frozen policy on Terminal-Bench 2.1, the harness evaluated unchanged on SWE-bench Verified.',
           'at': 'S4.T3', 'cols': ['Policy', 'Benchmark', 'H0', 'RRSI', 'Δ'],
           'rows': [[L[i]] + L[i + 1:i + 5], [L[i]] + L[i + 5:i + 9], [L[i + 9]] + L[i + 10:i + 14], [L[i + 9]] + L[i + 14:i + 18]]}
L = blocks['S4.T4']
T['t4'] = {'cap': 'Table 4: cross-model transfer on Terminal-Bench 2.1; the harness evolved with Gemini 3.5 Flash run unchanged with Gemini 3.1 Flash Lite.',
           'at': 'S4.T4', 'cols': ['Evaluation policy', 'H0', 'RRSI', 'Δ'],
           'rows': rows(L, 'Gemini 3.5 Flash (search policy)', 4, 'Table')}
L = blocks['A5.T5']
T['t5'] = {'cap': 'Table 5: hyperparameters used by RRSI in each evolution setting ("fixed without consulting held-out or OOD benchmarks").',
           'at': 'A5.T5', 'cols': ['Hyperparameter', 'Role', 'Coding', 'Agentic workspace', 'Engineering design'],
           'rows': [[r[0].replace('$', '').replace('\\mathrm{', '').replace('}', '').replace('{', '').replace('\\delta', 'δ').replace('\\beta_', 'β_').replace('\\min', 'min').replace('\\max', 'max')] + r[1:] for r in rows(L, '$T$', 5, 'Table')]}
L = blocks['A6.T8']
i = L.index('Coding, R0-A')
T['t8'] = {'cap': 'Table 8: representative harness-evolution decisions from RRSI.', 'at': 'A6.T8',
           'cols': ['Domain / Round', 'Harness change', 'Outcome', 'What it illustrates'],
           'rows': [[re.sub(r'\$([^$]*)\$', r'\1', x).replace('\\rightarrow', '→').replace('\\%', '%') for x in L[j:j + 4]] for j in range(i, i + 16, 4)]}
# Tables 6 and 7 (new in version 3) span domain and benchmark over rows, so read them by role: the same nine splits in the same order
num = lambda x: x.replace('$', '').replace('+', '')
L = [x for x in blocks['A5.T6'] if x.startswith('$') and x != '$\\Delta$']
SPL = ['Terminal-Bench 2.1', 'SWE-bench Verified', 'Harvey LAB evolve', 'Harvey LAB ID held-out', 'JobBench', 'GDPval', 'APEX-Agents', 'EngDesign', 'Frontier-Eng']
assert len(L) == 18, L
T['t6'] = {'cap': 'Table 6: paired task-level bootstrap on the gain of RRSI over H0, 10,000 resamples, percentile method.', 'at': 'A5.T6',
           'cols': ['Split', 'Gain', 'Low', 'High'], 'rows': [[SPL[i], num(L[2 * i])] + num(L[2 * i + 1]).strip('[]').split(',') for i in range(9)]}
L = [x for x in blocks['A5.T7'][:-1] if re.fullmatch(r'\d+\.\d', x)]
assert len(L) == 30, L
T['t7'] = {'cap': 'Table 7: two independent repetitions of every evolution run.', 'at': 'A5.T7', 'cols': ['Split', 'H0', 'Run 1', 'Run 2'],
           'rows': [[n] + L[3 * i:3 * i + 3] for i, n in enumerate(SPL[:7] + ['OOD average'] + SPL[7:])]}
L = blocks['A6.T9']
tex = lambda x: re.sub(r'\$([^$]*)\$', r'\1', x).replace('\\rightarrow', ' →').replace('\\times', '×').replace('H_{0}', 'H0')
T['t9'] = {'cap': 'Table 9: the final harness of the two strongest prior harnesses against RRSI\'s.', 'at': 'A6.T9', 'cols': ['Method', 'Evolve → OOD average', 'What the final harness accumulated', 'Why it does or does not transfer'],
           'rows': [[tex(x) for x in L[i:i + 4]] for i in (L.index(k) for k in ('Meta-Harness', 'TTHE', 'RRSI'))]}
F = json.load(open('inputs/figs.json'))
T['fig1a'] = F['fig1a']; T['fig4a'] = F['fig4a']
T['fig1bcd'] = {'labels': F['fig1bcd_labels'], 'panels': ['SWE-bench Verified', 'JobBench, GDPval, APEX-Agents (mean)', 'Frontier-Eng'], 'order': ['H0', 'prior average', 'RRSI']}
T['fig4b'] = {'steps': {'H0': 21.2, 'RRSI': 26.3, 'TTHE': 27.3, 'Meta-Harness': 28.7, 'HarnessX': 29.5, 'AHE': 34.6}, 'how': 'printed bar labels, figures/efficiency.pdf'}
T['fig3'] = {'how': 'printed labels, figures/main_results.pdf',
             'bars': [['Coding', 'Terminal-Bench 2.1', 'Evolve', 74.2, 80.2], ['Coding', 'SWE-bench Verified', 'OOD', 82.0, 83.8],
                      ['Agentic workspace', 'Harvey LAB', 'Evolve', 89.4, 90.5], ['Agentic workspace', 'Harvey LAB', 'ID held-out', 86.9, 89.2],
                      ['Agentic workspace', 'JobBench', 'OOD', 36.0, 40.7], ['Agentic workspace', 'GDPval', 'OOD', 48.8, 52.3],
                      ['Agentic workspace', 'APEX-Agents', 'OOD', 34.2, 37.9], ['Engineering design', 'EngDesign', 'Evolve', 50.0, 54.9],
                      ['Engineering design', 'Frontier-Eng', 'OOD', 17.7, 22.0]]}
lab = [w[0] for w in F['fig3_labels']]
for b in T['fig3']['bars']:  # every bar value is printed in the PDF's text layer
    assert '%.1f' % b[3] in lab and '%.1f' % b[4] in lab, b
json.dump(T, open('tables.json', 'w'), ensure_ascii=False, indent=1)
g6 = {r[0]: r for r in T['t6']['rows']}
g7 = {r[0]: r for r in T['t7']['rows']}
for b, n in zip(T['fig3']['bars'], SPL):  # Figure 3's gain view: Table 6's interval and the gain of the second search (Table 7)
    assert g7[n][1:3] == ['%.1f' % b[3], '%.1f' % b[4]] and '%.1f' % (b[4] - b[3]) == g6[n][1], (b, n)
    b += [float(g6[n][2]), float(g6[n][3]), round(float(g7[n][3]) - float(g7[n][1]), 1)]
json.dump(T, open('tables.json', 'w'), ensure_ascii=False, indent=1)
for k in ('t1', 't2', 't3', 't4', 't5', 't6', 't7', 't8'): print(k, T[k]['rows'][:2] if k != 't8' else T[k]['rows'][0][:1], len(T[k]['rows']))
