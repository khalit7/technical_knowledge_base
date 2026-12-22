"""The Reading tab's numbers and code against their sources. Run after build.sh:
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B src/check_numbers.py
1. every "a × b + c × d = e" chain written in digits is worked out again, at its printed precision;
2. numbers of the world's numbers.json and of out/numbers.json are formatted and must be on the tab;
3. facts that the text states in words are asserted; the printed code is rerun and its output must be the real one."""
import contextlib, html, io, json, math, os, re, sys, warnings
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.dont_write_bytecode = True; warnings.filterwarnings('ignore', message='reduction: .mean.')
full = open(os.path.join(H, '../index.html')).read(); cut = full[full.index('id="t-read"'):full.index('id="t-adv"')]
raw = re.sub(r'<script.*?</script>|<style.*?</style>|<svg.*?</svg>', ' ', cut, flags=re.S)
plain = html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<(?=/?(?:td|th|p|li|tr|div|h\d|summary)\b)', '\n<', raw)))
page = re.sub(r'[ \u00a0]+', ' ', plain).replace('−', '-'); page = re.sub(r'(?<=\d),(?=\d{3}(?!\d))', '', page)
load = lambda f: json.load(open(os.path.join(H, f)))
W = load('../../src/world/numbers.json'); world = {k: v['value'] for k, v in W['by_hand'].items()}; grown = {k: v['value'] for k, v in W['grown'].items()}; N = load('out/numbers.json'); B = load('out/blocks.json')
bad = 0; done = dict(chains=0, numbers=0, facts=0); ln = math.log


def fail(*a):
    global bad
    bad += 1; print(*a)


num = r'\(?-?\d+(?:\.\d+)?(?:/\d+)?\)?'
for line in page.split('\n'):
    for m in re.finditer(rf'(?<![\w.(×÷+/-])({num}(?: [×÷+-] {num})+) = (-?\d+(?:\.\d+)?(?:/\d+)?)(?!\d|\.\d| [×÷])', line):
        head = line[:m.start()].rstrip()
        if head[-1:] in '×÷+-/' and head[-1:]: continue
        v = eval(re.sub(r'(\d+)/(\d+)', r'(\1/\2)', m.group(1)).replace('×', '*').replace('÷', '/')); w = eval(m.group(2)); d = len(m.group(2).partition('.')[2]); done['chains'] += 1
        if abs(v - w) > (1e-9 if '/' in m.group(2) else .5 * 10 ** -d + 1e-9 + (.0015 if d else 0)): fail('ARITHMETIC', m.group(0), 'is', v)


def on(v, d=0):
    done['numbers'] += 1; s = f'{v:.{d}f}'
    if not re.search(r'(?<![\d.])' + re.escape(s) + r'(?![\d]|\.\d)', page): fail('NOT ON PAGE', s)


def fact(c, s):
    done['facts'] += 1
    if not c: fail('FACT', s)


on(world['truth.entropy'], 3); on(world['truth.cross_entropy'], 3); on(world['truth.kl_p_q'], 3); on(world['truth.kl_q_p'], 3); on(world['truth.entropy_q_bits'], 3)
M = N['model']; fact(abs(M['X'] - world['truth.cross_entropy']) < 1e-9 and abs(M['KL_rev'] - world['truth.kl_q_p']) < 1e-9, 'the world agrees')
for v in M['surprise'] + M['surprise_bits'] + M['terms'] + M['extra'] + M['ratio']: on(v, 3)
on(M['X_bits'], 3); on(N['wrong_questions']['X_bits'], 2); on(N['wrong_questions']['KL_bits'], 2); on(N['habit']['even_bits'], 3)
for v in M['ratio']: on(1 - v, 3)
for a, b in zip((.25, .25, .5), M['ratio']): on(a * (1 - b), 3)
fact(all(e >= 1 - r for e, r in zip(M['extra'], M['ratio'])) and round(M['extra'][1], 3) == round(1 - M['ratio'][1], 3) and M['extra'][1] - (1 - M['ratio'][1]) < 3e-4, 'the inequality row by row; dog differs in the fourth decimal')
for k in ('1', '2', '4'): on(N['blocks'][k], 3)
on(math.log2(2000), 2); on(.02 * math.log2(100) - .98 * math.log2(.98), 3); on(5 / 3, 3); fact(round(math.exp(-10), 5) == .00005, 'e to the -10')
on(sum(N['four']['forward']), 3); on(sum(N['four']['reverse']), 1); D = N['descent']; fact(round(D[10][1], 4) == .0001, 'after ten updates')
h = N['humps']; on(h['forward']['sd'], 3); on(h['reverse']['mu'], 3); on(h['reverse']['sd'], 3); on(100 * h['forward']['valley'], 1); on(100 * h['valley_truth'], 1)
for k in ('forward', 'reverse'): on(h[k]['forward'], 3); on(h[k]['reverse'], 3)
on(ln(2), 3); on(math.exp(world['truth.entropy']), 2); on(math.exp(world['truth.cross_entropy']), 2); on(ln(3), 3)
for k, d in (('uniform (ln 2000)', 0), ('single-word frequencies', 0), ('last word only, counts', 1)): on(N['yard'][k][0], 3); on(N['yard'][k][1], d)
on(grown['grown.perplexity'], 1); on(grown['grown.average_entropy'], 3); L = ln(grown['grown.perplexity']); on(L, 3); on(2 * L, 3); on(math.exp(2 * L), 1); on(2 ** L, 1)
c = N['contexts']; a, b = c['. once upon a'], c['the cat and the']; on(a['H'], 2); on(a['as_many'], 2); on(b['H'], 2); on(b['as_many'], 0); on(a['top'][0][1], 3); fact(a['top'][0][0] == 'time', 'time')
on(N['merged_100']['loss'], 3); on(N['merged_100']['perplexity'], 1); on(100 * N['merged_100']['merged_share'], 1)
R = N['real']; g = R['en']['gpt2']; on(R['en']['bytes']); on(g['tokens']); on(g['nats'], 1); on(g['bits'], 1); on(g['loss'], 3); on(g['bits'] / 8, 0)
for t, m in (('en', 'gpt2'), ('code', 'gpt2'), ('fr', 'SmolLM2-135M'), ('fr', 'Qwen2.5-0.5B')): on(R[t][m]['tokens']); on(R[t][m]['ppl'], 1); on(R[t][m]['bpb'], 3)
on(R['en']['Qwen2.5-0.5B']['bpb'], 3); on(N['compress']['brotli -q 11'], 2); fact(min(N['compress'].values()) == N['compress']['brotli -q 11'], 'brotli is the best'); on(load('inputs/measured.json')['texts']['code']['models']['openai-community/gpt2']['ws_tokens']); fact(1.45 < R['code']['gpt2']['bpb'] / g['bpb'] < 1.55, 'half as much again')
on(math.log2(27), 2)  # Shannon 1951: 4.03, 3.32 (27 signs, section 2; he prints log2 27 = 4.7549 as 4.76); 1.3 and 0.6 (table of section 6, column 100), read in the paper
fact(all(s in page for s in ('4.75', '4.03', '3.32', '0.6 and 1.3')), 'Shannon')
on(N['common_words']['own_entropy'], 3); fact(abs(N['common_words']['loss'] - N['yard']['single-word frequencies'][0]) < 1e-3, 'the two routes to 5.404 agree')
for x in '123':
    q_, p_, r_, l_ = N['strips'][x]; on(q_, 4); on(p_, 4); on(r_, 3); on(l_, 3)
on(R['fr']['SmolLM2-135M']['loss'], 3); on(R['fr']['Qwen2.5-0.5B']['loss'], 3); on(100 * (R['fr']['SmolLM2-135M']['loss'] / R['fr']['Qwen2.5-0.5B']['loss'] - 1)); on(100 * (R['fr']['SmolLM2-135M']['bpb'] / R['fr']['Qwen2.5-0.5B']['bpb'] - 1)); on(.25 * ln(1.4), 3); on(.5 * ln(1.25), 3); on(.5 * ln(1.25) - .25 * ln(1.4), 3)
on(29 / 9, 3); on(29 / 18, 3)  # nine even pairs: seven take 3 questions, two take 4 (Huffman)
fact(round(N['strips']['sum_0.01'], 3) == .692, 'strips add up to the reverse KL'); fact([R[t]['bytes'] for t in ('en', 'code', 'fr')] == [10376, 6680, 5953], 'bytes'); on(6680); on(5953); on(math.sqrt(4.36), 3); on(math.log2(3) - 1.5, 3)
rng = np.random.default_rng(0); Q = rng.dirichlet([1, 1, 1], 20000); p = np.array([.25, .25, .5]); fact((-(np.log(Q) @ p)).min() >= world['truth.entropy'], 'no model of 20,000 is below the floor')
fact(N['versions']['torch'].startswith('2.15.0') and N['versions']['numpy'] == '2.5.5', 'versions')
text = html.unescape(re.sub(r'<[^>]+>', '', raw)); space = {}
for i, src in enumerate(re.split(r'# --- \d+\n', open(os.path.join(H, 'build_it.py')).read())[1:], 1):
    out = io.StringIO()
    with contextlib.redirect_stdout(out): exec(compile(src, 'build_it.py', 'exec'), space)
    if out.getvalue() != B[f'b{i}']['out']: fail('OUTPUT CHANGED', i)
    for part in (src.strip(), out.getvalue().strip()):
        if part not in text: fail('CODE OR OUTPUT NOT ON PAGE', i, part[:60])
print(done, 'problems', bad); sys.exit(1 if bad else 0)
