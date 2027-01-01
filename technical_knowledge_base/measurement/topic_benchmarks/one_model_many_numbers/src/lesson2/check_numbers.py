"""Works the page's numbers out again from our kept runs, the extracts in inputs/ and plain arithmetic, and looks each one up in the built page. usage: python3 check_numbers.py"""
import html, json, math, os, re, subprocess, sys
H = os.path.dirname(os.path.realpath(__file__)); W = f'{H}/../../../src/world'
raw = open(f'{H}/../../index.html').read(); t = html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', re.sub(r'<(script|style)\b.*?</\1>', ' ', raw, flags=re.S)))); bad = n = 0
def has(*words):
    global bad, n
    for w in words:
        n += 1
        if str(w) not in t: bad += 1; print('not on the page:', w)
J = lambda f: json.load(open(f)); T = J(f'{W}/runs/numbers.json')['think']; G = J(f'{W}/runs/grades/think.json')
arc = {e['name']: e for e in J(f'{H}/inputs/arc_agi_3.json')}; tb = {(r['model'], r['effort']): r for r in J(f'{H}/inputs/tbench_4_1.json')}; mx = J(f'{H}/inputs/arxivmath_nov_2026.json')
bar = lambda p, k: 196 * math.sqrt(p * (1 - p) / k)
f, k = T['fast'], T['think']
has(*[f"{f['under_limit'][x]['pct']}%" for x in ('256', '512', '1024', '2048')]); has(f"{f['majority_of_5']['pct']}%", f"any of the five; all five the same answers {f['any_of_5']['k']}; {f['all_5']['k']}", f"{k['each_try']['pct']:.0f}%")
fin = [(x[0], g) for _, g, v in G['fast'] for x in v if x[0]]; tf = [(v[0][0], g) for _, g, v in G['think'] if v[0][0]]
has(f"{sum(a == g for a, g in fin)} of these {len(fin)} right = {100 * sum(a == g for a, g in fin) / len(fin):.0f}%", f"43 of these 54 right = {100 * sum(a == g for a, g in tf) / len(tf):.0f}%", f"500 answers − {500 - len(fin)} cut off = {len(fin)} finished"); assert len(tf) == 54 and sum(a == g for a, g in tf) == 43
V = {i: (g, [x[0] or '-' for x in v]) for i, g, v in G['fast']}
import importlib.util; src = open(f'{H}/votes.py').read(); tries = eval(re.search(r'tries = (\{.*?\n\})', src, re.S)[1])
assert [(g, ' '.join(a)) for g, a in (V[i] for i in (10465, 1049, 4249, 1450, 3459))] == list(tries.values()); assert V[2611] == ('E', ['E', 'E', '-', 'D', 'D'])
has('E, E, nothing, D, D')
# the 54 questions that were finished with thinking, in the run without it; the 25 mixed questions; the 32 whose tries differ
done = {i for i, _, v in G['think'] if v[0][0]}; r54 = sum(a == g for i, (g, v) in V.items() if i in done for a in v); has(f"{r54} of {5 * len(done)} right, {100 * r54 / 5 / len(done):.0f}%")
vote = lambda v: next(a for a in v if a != '-' and v.count(a) == max(v.count(b) for b in v if b != '-')); mixed = [(g, v) for g, v in V.values() if 0 < v.count(g) < 5]; cut = [(g, v) for g, v in mixed if '-' in v]; differ = [(g, v) for g, v in V.values() if len(set(v)) > 1]
assert all(vote(v) == g for g, v in cut); has(f"{f['any_of_5']['k']} − {f['all_5']['k']} = {len(mixed)} questions", f"in {len(cut)} of these {len(mixed)}", f"on {len(differ)} questions", f"on the other {len(differ) - len(mixed)}", f"right on {sum(vote(v) == g for g, v in mixed)} of the {len(mixed)}")
for e in ('low', 'medium', 'high', 'xhigh', 'max'): r = tb['GPT-6 Astra', e]; has(f"{100 * r['passed'] / 330:.1f}%", f"${r['cost']:,}")
L = lambda e: tb['GPT-6 Astra', e]; has(f"${L('high')['cost'] - L('low')['cost']} more", f"another ${L('max')['cost'] - L('high')['cost']}", f"{100 * (L('high')['passed'] - L('low')['passed']) / 330:.1f} points", f"{100 * L('low')['any5']:.1f}%", f"{100 * 232 / 330:.1f}%", f"{100 * 146 / 198:.1f}%")
for a, b in (('GPT-6.3 Astra', 'Max'), ('Claude Opus 5.6', 'XHigh')):
    for q in ('', ' - Provider Adapter'): e = arc[f'{a}{q} ({b})']; has(f"${e['cost']:,}", f"{e['score']:.1f}%" if e['score'] < 100 else '100%')
for e in ('XHigh', 'High', 'Medium', 'Low', 'None'):
    for q in ('', ' - Provider Adapter'): x = arc[f'GPT-6 Astra{q} ({e})']; has(f"${x['cost']:,}", f"{x['score'] - (0.01 if e == 'High' and q else 0) + 0.001:.1f}%")
has(f"{100 * mx['right'] / 49:.1f}%", f"{96.4 - 55.1:.1f} points", f"22/49 = {2200 / 49:.1f} points", f"{100 - 86.6:.1f} points", f"{100 - 83:.1f} points", f"{100 * 638 / 642:.1f}%", f"{100 * 222 / 272:.1f}%", '17.8 points', f"{98.6 - 62.7:.1f} points", f"{90.2 - 78.5:.1f} points", f"{70.1 - 58:.1f}", f"{63.8 - 62.9:.1f}")
g2 = lambda p, q: 196 * math.sqrt((p * (1 - p) + q * (1 - q)) / 445); has(f'±{g2(.58, .629):.1f} points', f'±{g2(.701, .638):.1f}. Tries', f'have ±{g2(.58, .701):.1f}', '4.9 and 6.3 points')
has(f'60 ± {bar(.6, 100):.1f}', f'64 ± {bar(.64, 100):.1f}', f'{bar(.88, 200):.1f} points', f'{.88 * .12 / 200:.6f}', f'{1.96 * math.sqrt(20):.1f}', f'{1.96 * math.sqrt(12):.1f}')
C = next(r for r in J(f'{W}/card.json')['rows'] if r['row'] == 2); has(f'{178 / 3.3:.1f}%', f'{205 / 3.3:.1f}%', f'{187 / 3.3:.1f}%', f'{233 / 3.3:.1f}%', f'{205 / 3.3 - 178 / 3.3:.1f} points', f'{70.6 - 62.1:.1f} points')
# the printed program, cut out of the page and run, gives the printed output
c, o = [html.unescape(re.sub(r'<[^>]+>', '', x)) for x in re.findall(r'<pre class="pr-code[^>]*>(.*?)</pre>', raw, re.S)]
assert subprocess.run([sys.executable, '-I', '-'], input=c, capture_output=True, text=True, check=True).stdout.strip() == o.strip(); print('numbers looked up', n, 'missing', bad, '; printed program runs and gives its output'); sys.exit(bool(bad))
