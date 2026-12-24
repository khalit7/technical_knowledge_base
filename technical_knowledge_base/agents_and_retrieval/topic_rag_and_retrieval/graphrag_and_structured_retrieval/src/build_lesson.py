"""Run by build.sh. Without arguments: writes parts/50_js_gw_data.js (what the lesson's figures need of runs/out/*.json).
With "text": copies stdin to stdout and fills the lesson's slots @@KEY@@ from runs/out/*.json and the prompt of runs/graph.py. The older @@key@@ of the Advanced tab come from facts.json (build.sh)."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); J = lambda f: json.load(open(f'{H}/runs/out/{f}')) if os.path.exists(f'{H}/runs/out/{f}') else {}
f17, op, hand, res = J('facts17.json'), J('opening.json'), J('relations_hand.json'), J('results.json'); n_ = lambda v: f'{v:,}'
def near(p):
    for k, v in f17['cosine'].items():
        if k == p: return v
if sys.argv[1:] == ['text']:
    src = open(H + '/runs/graph.py').read(); g = {}; exec(re.search(r'PROMPT = """.*?"""', src, re.S)[0], g); esc = lambda t: html.escape(t.strip('\n'), quote=False)
    assert (hand['says it'], hand['a condition is lost'], hand['does not say it']) == (53, 3, 4)
    p, n, z = 7 / 60, 60, 1.96; c = (p + z * z / 2 / n) / (1 + z * z / n); d = z * (p * (1 - p) / n + z * z / 4 / n / n) ** .5 / (1 + z * z / n)
    F = {'PROMPT': esc(g['PROMPT'].format(n=12, text='...')), 'LIBTOK': '1.7 million', 'NREL': n_(J('names_scifact.json')['relations']), 'R60': f'{100 * (c - d):.1f} to {100 * (c + d):.1f}', 'BCNAMES': str(f17['names with "breast cancer"']), 'ONEPCT': f"{100 * f17['things in one text only'] / f17['things']:.0f}"}
    assert round(f17['tokens of all abstracts'] / 1e6, 1) == 1.7
    t = json.load(open(H + '/reading_time.json')) if os.path.exists(H + '/reading_time.json') else {'read': '?', 'adv': '?'}; F |= {'READ': t['read'], 'ADV': t['adv']}
    if os.path.exists(H + '/slots.py'): sys.path.insert(0, H); import slots; F |= slots.fill(J, n_, esc)
    sys.stdout.write(re.sub(r'@@([A-Z][A-Z0-9_]*)@@', lambda m: F.get(m[1], m[0]), sys.stdin.read())); sys.exit()
P = [('circadian cycles / circadian rhythms', 1), ('birthweight / birth weight', 1), ('TB / tuberculosis', 1), ('increased endometrial cancer risk / reduced risk of endometrial cancer', 0), ('MicroRNA-21 / MicroRNA-22', 0), ('long introns / short introns', 0)]
d = {'open': [{'q': x['question'], 't': [p['title'].rstrip('.') for p in x['passages'][:5]]} for x in op], 'near': [[*k.split(' / '), near(k), ok] for k, ok in P],
 'triples': [[['placental weight', 'is positively associated with', 'maternal risk of breast cancer'], '"Placental weight is positively associated with maternal risk of breast cancer."', 'ok', 'the text says it'],
  [['birthweight', 'is associated with', 'risk of breast cancer'], '"... a positive link between birthweight and <b>premenopausal, but not postmenopausal</b>, breast cancer."', 'half', 'a condition is lost, and the direction'],
  [['hypersensitive response', 'triggers', 'hypersensitive cell death'], '"... confirms the production of <b>NO</b> [nitric oxide] during the hypersensitive response and supports [its] role as a trigger of hypersensitive cell death"', 'bad', 'the text says it of nitric oxide'],
  [['Transgenic mice', 'develop', "highly vascularized Kaposi's sarcoma-like tumors"], '"Transgenic mice <b>expressing ORF74</b> [a gene of a virus] ... develop highly vascularized Kaposi\'s sarcoma-like tumors."', 'half', 'a condition is lost']]}
if os.path.exists(H + '/slots.py'): sys.path.insert(0, H); import slots; d |= slots.data(J)
open(f'{H}/parts/50_js_gw_data.js', 'w').write('// written by src/build_lesson.py from src/runs/out/*.json; do not edit by hand\nwindow.GWD=' + json.dumps(d, separators=(',', ':'), ensure_ascii=False).replace('</', '<\\/') + ';\n')
