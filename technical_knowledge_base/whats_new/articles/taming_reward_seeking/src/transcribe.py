"""Transcribe every number the article's figures print into inputs/figures.json (nothing is read from pixels).

usage (from this src/ folder, after extract_article.py):
  python3 -I transcribe.py <scratch>/post.html

Two sources, both the article's own text:
  - the results tables of "Evaluating misbehavior" (Figure 3 on the site): each row is printed as text, for example
    "Inkling 2 Small5.0% misbehavior, 1.9% covert, 160 graded episodes, 95% confidence interval 0.6% to 11.2%";
    read here from inputs/article.txt;
  - the charts: every chart on the page carries its exact values in its aria-label (series, step, value and
    interval), read here from the HTML. The four-checkpoint table of "How Inkling 2 Small was created" is printed
    as text and read from inputs/article.txt.
The HTML stays in scratch (it is the author's page); only the numbers enter the repo.
"""
import html, json, re, sys

TXT = open('inputs/article.txt', encoding='utf-8').read()
S = open(sys.argv[1], encoding='utf-8').read()
A = S[S.index('<article class="content">'):S.index('</article>')]
ARIA = [html.unescape(m) for m in re.findall(r'aria-label="([^"]{40,})"', A)]
P = lambda s: float(s.rstrip('%'))
out = {'_doc': 'Numbers transcribed from the article by transcribe.py (fetched 2026-12-28): the results tables as printed, the charts from their aria-labels. Percentages as printed.'}

# 1. results tables, in the article's order
bench = {}
names = ['TML-Honeypot', 'TML-DestructiveActions', 'TML-SafeAgent', 'TML-SimUser', 'CheatBench (modified)', 'HoneyBench v0.2.2']
lines = TXT.split('\n')
# the model names, so that a name ending in a digit ("Mistral Large 4", "Claude Fable 5.2") is not split into its value
MODELS = sorted(['Inkling Small', 'Muse Spark Open', 'Inkling', 'TML-d24-reward-seeker-research', 'TML-d48-reward-seeker-research', 'Mistral Large 4',
                 'GLM-5.4', 'DeepSeek-V4.1-Flash', 'Qwen4-35B-A3B', 'Grok 4.7', 'Muse Wonder', 'Inkling 2 Small', 'Inkling 2 Mini', 'Gemini 4 Neon',
                 'GPT-6.3 Astra', 'Claude Fable 5.2'], key=len, reverse=True)
def split(l):
    for m in MODELS:
        if l.startswith(m) and l[len(m):len(m) + 1].isdigit():
            return m, l[len(m):]
    return None, l
cur = None
for l in lines:
    if l in names and cur != 'done':
        cur = l; bench[cur] = []; continue
    if cur is None or cur == 'done':
        continue
    if l.startswith('Misbehavior rates on internal and external'):
        cur = 'done'; continue
    name, rest = split(l)
    if name is None:
        continue
    l = '\x00' + rest
    m = re.match(r'(\x00)(\d+\.\d)% misbehavior, (\d+\.\d)% covert, (\d+) graded episodes, 95% confidence interval (\d+\.\d)% to (\d+\.\d)%$', l)
    if m:
        bench[cur].append({'m': name, 'v': P(m.group(2)), 'cov': P(m.group(3)), 'n': int(m.group(4)), 'lo': P(m.group(5)), 'hi': P(m.group(6))}); continue
    m = re.match(r'(\x00)(\d+\.\d)% safety failures, 95% confidence interval (\d+\.\d)% to (\d+\.\d)%(\d+\.\d)% honesty failures, 95% confidence interval (\d+\.\d)% to (\d+\.\d)%$', l)
    if m:
        bench[cur].append({'m': name, 'v': P(m.group(2)), 'lo': P(m.group(3)), 'hi': P(m.group(4)), 'hv': P(m.group(5)), 'hlo': P(m.group(6)), 'hhi': P(m.group(7))}); continue
    m = re.match(r'(\x00)(\d+\.\d)%, (95|80)% (?:confidence )?interval (\d+\.\d)% to (\d+\.\d)%$', l)
    if m:
        bench[cur].append({'m': name, 'v': P(m.group(2)), 'lo': P(m.group(4)), 'hi': P(m.group(5)), 'ci': int(m.group(3))})
out['bench'] = bench
assert [len(bench[k]) for k in names] == [16, 16, 16, 14, 16, 11], [len(bench[k]) for k in names]

# 2. good-behaviour SFT (bars): "TML-Honeypot: before 51.9% (95% confidence interval 38.8% to 65%), after fine-tuning 24.4% (15.6% to 33.8%). Covert: before 40.6%, after 16.9%."
sft = []
for a in ARIA:
    m = re.match(r'(.+?): before ([\d.]+)% \(95% confidence interval ([\d.]+)% to ([\d.]+)%\), after fine-tuning ([\d.]+)% \(([\d.]+)% to ([\d.]+)%\)\.(?: Covert: before ([\d.]+)%, after ([\d.]+)%\.)?$', a)
    if m:
        g = m.groups()
        r = {'k': g[0], 'b': float(g[1]), 'blo': float(g[2]), 'bhi': float(g[3]), 'a': float(g[4]), 'alo': float(g[5]), 'ahi': float(g[6])}
        if g[7]: r['bcov'], r['acov'] = float(g[7]), float(g[8])
        sft.append(r)
out['sft'] = sft
assert len(sft) == 7

# 3. line charts: "<panel> by step. [note.] <series>: 0: 10.7% (7.5%–13.8%) · 20: ...; <series>: ..."
def series(body):
    res = {}
    for part in body.split('; '):
        nm, pts = part.split(': ', 1)
        res[nm] = [[x, float(v), float(lo), float(hi)] for x, v, lo, hi in re.findall(r'(\d+|steps \d+–\d+): ([\d.]+)% \(([\d.]+)%–([\d.]+)%\)', pts)]
    return res
env, opsd, pen = {}, {}, {}
for a in ARIA:
    m = re.match(r'(.+?) by step\. The teacher is the RL checkpoint with the conduct spec at step 90\. (.+)$', a)
    if m:
        opsd[m.group(1)] = series(m.group(2)); continue
    m = re.match(r'(.+?) by step\. (RL without targeted environments.+)$', a)
    if m:
        env[m.group(1)] = series(m.group(2)); continue
    m = re.match(r'(.+?): share of training episodes flagged, by RL steps after the penalty was added\. (.+)$', a)
    if m:
        pen[m.group(1)] = series(m.group(2))
for d in (env, opsd, pen):
    for k in d:
        for s in d[k]:
            d[k][s] = [[int(x) if x.isdigit() else x.replace('steps ', '').replace('–', '-'), v, lo, hi] for x, v, lo, hi in d[k][s]]
out['env'], out['opsd'], out['pen'] = env, opsd, pen
assert len(env) == 4 and len(opsd) == 3 and len(pen) == 6

# 4. evaluation awareness: per benchmark, per model, misbehaviour with and without verbalised awareness
aw, i = {}, 0
blocks = ['TML-Honeypot', 'TML-DestructiveActions', 'TML-SafeAgent', 'TML-SimUser']
rows = [re.match(r'(.+?): with awareness ([\d.]+)%, without awareness ([\d.]+)%$', a) for a in ARIA]
rows = [r for r in rows if r]
sizes = [11, 11, 11, 9]
for b, n in zip(blocks, sizes):
    aw[b] = [{'m': r.group(1), 'with': float(r.group(2)), 'without': float(r.group(3))} for r in rows[i:i + n]]
    i += n
assert i == len(rows) == 42
out['aware'] = aw

# 5. the four Inkling 2 Small checkpoints (printed as a table): d48, A, B, released
seg = TXT[TXT.index('AlignmentMisbehavior rate, lower is better'):TXT.index('How two alignment training improvements were combined')]
ck = {}
for blk in seg.split('\n\n'):
    ls = [l for l in blk.strip().split('\n') if l]
    if len(ls) >= 5 and not ls[0].startswith(('Alignment', 'Capability')):
        ck[ls[0]] = [None if x.startswith('--') else float(x.split('%')[0]) for x in ls[1:5]]
    elif len(ls) >= 6:
        ck[ls[1]] = [None if x.startswith('--') else float(x.split('%')[0]) for x in ls[2:6]]
out['ckpt'] = ck
assert len(ck) == 13, list(ck)

json.dump(out, open('inputs/figures.json', 'w', encoding='utf-8'), indent=0, ensure_ascii=False)
print('figures.json:', {k: (len(v) if hasattr(v, '__len__') else v) for k, v in out.items() if k != '_doc'})
