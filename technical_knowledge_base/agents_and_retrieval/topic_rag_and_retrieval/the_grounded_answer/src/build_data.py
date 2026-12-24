"""Run by build.sh. Without arguments: writes parts/50_ga_data.js (what the figures need of runs/out.json and runs/3_judge.json).
With "code": copies stdin to stdout and fills the slots: runs/check_quote.py, its real output, the reading time."""
import contextlib, html, io, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); o = json.load(open(f'{H}/runs/out.json'))
if sys.argv[1:] == ['code']:
    src = open(f'{H}/runs/check_quote.py').read().strip('\n'); b = io.StringIO(); s = sys.stdin.read()
    with contextlib.redirect_stdout(b): exec(src, {})
    t = json.load(open(f'{H}/reading_time.json'))
    for a, x in (('@@CODE@@', html.escape(src, quote=False)), ('@@OUT@@', html.escape(b.getvalue().strip('\n'), quote=False)), ('@@READ@@', t['read']), ('@@ADV@@', t['adv'])): s = s.replace(a, x)
    sys.stdout.write(s); sys.exit()
K = (1, 3, 5, 10); d = {}; R = o['depth']['right']
a = o['form']['the self-harm claim']['new']; d['form'] = [[k, html.escape(re.search(rf'^{k}: (.*)$', a, re.M).group(1), quote=False).replace('[1]', '1')] for k in ('Passage', 'Quote', 'Comparison', 'Verdict')]
d['depth'] = {'ev': {k: o['depth']['evidence in the prompt, of 188'][f'k{k}'] for k in K}, 'right': {k: R[f'k{k}']['188']['right'] for k in K}, 'unable': {k: R[f'k{k}']['112']['unable'] for k in K}, 'neither': {k: R[f'k{k}']['112']['neither'] for k in K}}
d['order'] = {k: [v['right'], v['names the right abstract']] for k, v in o['order']['right of 188'].items()}
r = o['rule']['right']; d['rule'] = {k: {'right': r[k]['188']['right'], 'wrong': 300 - r[k]['188']['right'] - r[k]['300']['unable'] - r[k]['300']['neither']} for k in ('must', 'new', 'strict')}
d['notes'] = {k: [['the older', v.get('only the older', 0)], ['the newer', v.get('only the newer', 0)], ['both', v.get('both', 0)]] for k, v in o['handbook'].items()}; assert all(sum(x[1] for x in v) == 20 for v in d['notes'].values())
S = [k for k in o['chain']['k3'] if k not in ('right without evidence in the prompt (among the first two)', 'right in all', 'claims')]; d['chain'] = {k: [o['chain'][f'k{k}'][z] for z in S] for k in K}; assert len(S) == 6 and all(sum(v) == 188 for v in d['chain'].values())
d['stages'] = ['not in the first hundred of the list', 'in the hundred, but not in the prompt', 'in the prompt, but wren says "Unable" or neither', 'in the prompt, wrong verdict', 'right verdict, but the quote is not exact, or from another abstract', 'right verdict, exact quote from an abstract with evidence']
if os.path.exists(f'{H}/alce_example.json'): d['alce'] = json.load(open(f'{H}/alce_example.json'))
open(f'{H}/parts/50_ga_data.js', 'w').write('// written by src/build_data.py from src/runs/out.json; do not edit by hand\nwindow.GAD=' + json.dumps(d, separators=(',', ':'), ensure_ascii=False) + ';\n')
