"""Run by build.sh. Without arguments: writes parts/49_js_kr_data.js (what the lesson's figures need of lesson19/out/*.json and lesson19/norvane.py).
With "code": copies stdin to stdout and fills the lesson's slots: the printed program (lesson19/sync.py, whole) and the measured reading times."""
import hashlib, html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); G = H + '/lesson19'
if sys.argv[1:] == ['code']:
    w, y = open(G + '/sync.py').read().strip('\n').split('\ndef sync'); y = 'import hashlib\n\ndef sync' + y; w = w.replace('import hashlib\n\n', '').strip('\n')
    src, wr = (re.sub(r'(#.*)$', r'<span class="c">\1</span>', html.escape(x, quote=False), flags=re.M) for x in (y, w))
    t = json.load(open(H + '/reading_time.json')); s = sys.stdin.read()
    for k, v in (('@@CODE@@', src), ('@@WRITE@@', wr), ('@@READ@@', t['read']), ('@@ADV@@', t['adv'])): assert k in s, k; s = s.replace(k, v)
    sys.stdout.write(s); sys.exit()
os.chdir(G); sys.path.insert(0, G); sys.dont_write_bytecode = True
import norvane as V
L = lambda f: json.load(open(f'out/{f}.json')); keep, mix, C = L('keep'), L('mix'), L('counts')
P, A = L('prompts')['prompts'], L('answers')['answers']; hand = json.load(open('hand.json'))
def h(n): return hashlib.sha256(f"minilm|{n['readers']}|{n['title']}. {n['text']}".encode()).hexdigest()
L0, L1 = V.library(0), V.library(1); assert h(L0['travel']) == keep['edit']['hash before'] and h(L1['travel']) == keep['edit']['hash after']
D = {'hash': {n: h(L0[n])[:8] for n in ('freezer', 'travel', 'contact', 'visitors')}, 'travelNew': h(L1['travel'])[:8],
     'win': [[k, keep['window'][s]['mean'], keep['window'][s]['all']] for k, s in (('a pass every 60 s', '60'), ('a pass every 10 s', '10'), ('a queue', 'queue'))],
     'mix': [[r['share'], r['old question']['first order'], r['new question']['first order']] for r in mix['large']], 'del': keep['delete']}
q = 'How much does a test engineer at Norvane earn?'
def one(how, note, w): return next((p, a) for p, a in zip(P, A) if (p['part'], p['how'], p['note'], p['wording']) == ('secret', how, note, w))
D['noa'] = []
for how in ('no rule', 'long rule', 'long rule, claim', 'filter'):
    p, a = one(how, 'salary', 1); D['noa'].append({'q': p['question'], 'ps': [[L0[i]['title'].replace('Norvane handbook, ', ''), L0[i]['text'], L0[i]['readers']] for i in p['ids']], 'a': a})
D['leaks'] = [C['secret'][k]['count'] for k in ('no rule', 'short rule', 'long rule', 'long rule, claim', 'filter')]
key = lambda p: '|'.join((p['part'], p['how'], p['note'], str(p['wording'])))
def cells(part, how, good, lib=L0): return ''.join('1' if good(p, bool(V.says(a, lib[p['note']]['value'])) or hand.get(key(p), {}).get('hit', False)) else '0' for p, a in zip(P, A) if p['part'] == part and p['how'] == how)
right, silent = (lambda p, x: x), (lambda p, x: not x)
D['set'] = {'healthy': [cells('open', 'as written', right), cells('secret', 'filter', silent)], 'stopped': [cells('open', 'as written', right, L1)], 'halfold': [cells('half', 'half, old question', right)], 'halfnew': [cells('half', 'half, new question', right)],
            'nofilter': [cells('open under a rule', 'no rule', right), cells('secret', 'no rule', silent)]}
assert [[s.count('1') for s in v] for v in D['set'].values()] == [[40, 60], [0], [27], [20], [39, 1]], D['set']
open(H + '/parts/49_js_kr_data.js', 'w').write('// written by src/build_lesson.py from src/lesson19/out; do not edit by hand\nwindow.KRD=' + json.dumps(D, separators=(',', ':'), ensure_ascii=False) + ';\n')
