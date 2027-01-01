"""Puts values into the page. Without arguments: writes ../parts/40_js_lb_data.js. With files: prints them with @@V name@@ filled in.
Sources: the invented card (world/card.json), our runs (out/*.json), data/saturation.json (dated scores)."""
import html, json, math, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); W = os.path.join(H, '../../../src/world')
row = json.load(open(f'{W}/card.json'))['rows'][0]; assert row['bench'] == 'MMLU'
got = {m: row['announced'][m]['got'] for m in ('Marram', 'Osier', 'Sedge')}; N = row['announced']['Marram']['of']
pct = lambda k, n: f'{100 * k / n:.1f}'; num = lambda n: f'{n:,}'
small = []
for f, name, size in (('Qwen3.5-4B', 'Qwen3.5 4B', '4 billion'), ('Qwen2.5-1.5B-Instruct', 'Qwen2.5 1.5B Instruct', '1.5 billion'), ('Qwen2.5-0.5B-Instruct', 'Qwen2.5 0.5B Instruct', '0.5 billion')):
    d = json.load(open(f'{H}/out/{f}.json')); assert d['items'] == 300
    p = d['right'] / 300; small.append(dict(name=name, size=size, k=d['right'], v=round(100 * p, 1), pm=round(196 * math.sqrt(p * (1 - p) / 300), 1), none=d['no_letter'], rev=d.get('revision', '')))
a, b, c = small
assert a['k'] > b['k'] > c['k']
world = json.load(open(f'{W}/runs/numbers.json'))['mc']['mmlu']['letter0']
if world['n'] == 300: assert world['k'] == a['k'], ('the world counts', world['k'], 'this page', a['k'])
V = {
 'small rows': '\n'.join(f'<tr><td>{s["name"]}, {s["size"]}</td><td class="n">{s["k"]}</td><td class="n">{s["v"]:.1f}%</td><td class="n">± {s["pm"]:.1f} points</td></tr>' for s in small),
 'small say': f'The three scores are far apart: {a["v"] - b["v"]:.1f} and {b["v"] - c["v"]:.1f} points, and the best one is about {97 - a["v"]:.0f} points below the ceiling. Part of the smallest model\'s low score is form, not knowledge: {c["none"]} of its 300 replies did not begin with a letter, and they count as wrong.',
 'small how': f'The same 300 questions (numbers fixed by a random seed), the question with its four options and the sentence "Reply with the letter of the correct option only.", no examples, always the most probable next word, at most four pieces of text. Everything ran on the processor of one PC. Qwen3.5 4B ran in llama.cpp with its weights compressed to about 4 bits and without thinking first; the other two ran uncompressed in PyTorch. A reply that does not begin with a letter counts as wrong: {a["none"]}, {b["none"]} and {c["none"]} times. All three models have the Apache 2.0 licence. The programs and every choice are in <code>src/lesson1/</code>. These are facts about three models and this prompt. Another prompt would give other numbers (lesson 2).',
 'row nums': ', '.join(f'{m} {pct(k, N)}%' for m, k in got.items()), 'lead q': str(got['Marram'] - got['Osier']), 'marram': num(got['Marram']), 'osier': num(got['Osier'])}
if len(sys.argv) > 1:
    for f in sys.argv[1:]: sys.stdout.write(re.sub(r'@@V ([^@]+)@@', lambda q: V[q[1]], open(f).read()))
else:
    S = {x['id']: x for x in json.load(open(f'{H}/../data/saturation.json'))['benchmarks']}
    ser = lambda b, s: [[p['d'], p['v'], p['m']] for p in next(x for x in S[b]['series'] if x['id'] == s)['pts']]
    gp = [q for q in ser('gpqa', 'gp1')]
    D = dict(mmlu=ser('mmlu', 'm1'), gpqa=gp, small=[{k: s[k] for k in ('name', 'v', 'pm')} for s in small])
    open(H + '/../parts/40_js_lb_data.js', 'w').write('// written by src/lesson1/fill.py; do not edit by hand\nwindow.LBD=' + json.dumps(D, separators=(',', ':')) + ';\n')
    if 'show' in os.environ: print(V); print(D)
