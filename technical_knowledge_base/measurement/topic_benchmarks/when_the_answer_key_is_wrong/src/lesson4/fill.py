"""Writes ../parts/40_js_wk_data.js: window.KR (MMLU-Redux for the stage and the map) and window.WKD (everything else the figures draw). All values come from ../inputs/ (recorded from the sources, see ../README.md)."""
import json, os
H = os.path.dirname(os.path.realpath(__file__)); J = lambda f: json.load(open(f'{H}/../inputs/{f}'))
rx, size, seq, T, F = J('redux_all.json'), J('mmlu_test_sizes.json')['test_n'], J('redux_seq.json')['seq'], J('tables.json'), J('facts.json')
CODE = {'wrong_groundtruth': 'w', 'bad_question_clarity': 'q', 'bad_options_clarity': 'p', 'no_correct_answer': 'n', 'multiple_correct_answers': 'm', 'expert': 'e'}
subjects = [dict(k=k, n=s['n'], t=size[k], c={CODE[t]: v for t, v in s.items() if t in CODE}) for k, s in sorted(rx['subjects'].items())]
KEEP = [0]  # only virology. Professional law and logical fallacies: the change is not beyond what a random choice of questions gives (sim_ranks.py). College chemistry and human sexuality: some scores before and after cannot come from the same answers (check_numbers.py)
def rows(i):  # score before, rank before among these ten (from HELM's rank), score after, rank after among these ten (as printed)
    return {m: [v[i][0], 1 + sum(w[i][1] < v[i][1] for w in T['REDUX_T2'].values()), v[i][2], v[i][3]] for m, v in T['REDUX_T2'].items()}
R3 = [rows(i) for i in KEEP]; names = [T['REDUX_T2_SUBJECTS'][i] for i in KEEP]; keys = [list(seq)[i] for i in KEEP]
KR = dict(redux=dict(subjects=subjects, seq={k: seq[k] for k in keys}, seqSubj=keys, t2subj=names, t2={m: [r[m] for r in R3] for m in T['REDUX_T2']}))
W = dict(hv=T['HLEV_T2'], fields=F['epoch_fields'], tools=F['tools'])
js = lambda x: json.dumps(x, ensure_ascii=False, separators=(',', ':'))
open(H + '/../parts/40_js_wk_data.js', 'w').write('// written by src/lesson4/fill.py; do not edit by hand\nwindow.WKD=' + js(W) + ';\n')
open(H + '/../parts/31_js_redux_data.js', 'w').write('// written by src/lesson4/fill.py; do not edit by hand\nwindow.KR=' + js(KR) + ';\n')
