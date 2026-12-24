"""Called by build.sh: prints the given part files with the programs and their recorded output filled in. A name that was not recorded stops the build.
@@CODE f@@ code/f.py; @@PIECE Class@@ a class of gpt.py (GPT with small_start); @@OUT f@@ a program's output; @@TEXT k@@ what a model wrote; @@STEPS@@ the first draws; @@SEEDS k@@ validation losses;
@@PLACES@@ losses by place; @@LONGER@@ the long runs; @@GELU@@ the gap of the other gelu after training; @@BYVIEW@@, @@LONG@@ errors; @@LINES@@, @@FULL@@ the length of gpt.py; @@T@@ the reading time."""
import html, json, os, re, sys, textwrap
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l7.json')); P = D['programs']['programs']; B = D['book']
e = lambda s: html.escape(s, quote=False); dot = lambda s: e(s).replace(' ', '·')
grey = lambda s: re.sub(r'(?m)(#.*)$', r'<span class="c">\1</span>', e(s))
SRC = open(H + '/code/gpt.py').read()


def piece(n):
    s = re.search(rf'(?ms)^class {n}\(.*?(?=^class |^def |\Z)', SRC).group(0).rstrip('\n')
    return grey(s + ('\n\n\n' + re.search(r'(?ms)^def small_start.*', SRC).group(0).rstrip('\n') if n == 'GPT' else ''))
def text(k):
    s = B['right']['highest'][:90] if k == 'highest' else B[k]['text'][:110]
    return e(re.sub(r'\n+', ' ', s).strip()) + ' ...'
def steps():
    r = ''.join(f"<tr><td><code>{dot(s['text'])}</code></td><td>{', '.join(f'<code>{dot(c)}</code> {p:.3f}' for c, p in s['top'][:3])}</td><td class=\"n\"><code>{dot(s['drawn'])}</code> {s['p']:.3f}</td></tr>" for s in B['right']['steps'][:6])
    return f'<div class="tw"><table class="sg-t sg-st"><thead><tr><th>text so far</th><th>most likely next</th><th class="n">drawn</th></tr></thead><tbody>{r}</tbody></table></div>'
def places():
    return '\n'.join(f"<tr><td>{n}</td>" + ''.join(f'<td class="n">{B[k]["by place"][i]:.3f}</td>' for i in (0, 1, 15, 16, 17, 32, 48, 62, 63)) + '</tr>' for n, k in (('A', 'right'), ('B', 'mask'), ('C', 'heads')))

def longer():
    L = D['longer']; c = lambda k, t: f"{min(r[t] for r in L[k]):.4f} to {max(r[t] for r in L[k]):.4f}"
    return '\n'.join(f'<tr><td>{int(t):,} steps</td><td class="n">{c("right", t)}</td><td class="n">{c("heads", t)}</td><td class="n">{sum(b[t] < a[t] for a, b in zip(L["right"], L["heads"]))} of {len(L["heads"])}</td></tr>' for t in ('600', '900', '1200', '3000'))


OUT = lambda n: e('\n'.join(textwrap.fill(l, 68) for l in P[n]['out'].split('\n')) if n == 'write' else P[n]['out'])
FILL = {'CODE': lambda n: grey(open(f'{H}/code/{n}.py').read().rstrip('\n')), 'PIECE': piece, 'OUT': OUT, 'TEXT': text, 'STEPS': lambda _: steps(), 'PLACES': lambda _: places(),
        'SEEDS': lambda k: f"{min(D['seeds'][k]):.4f} to {max(D['seeds'][k]):.4f}", 'LONGER': lambda _: longer(), 'GELU': lambda _: f"{D['round1']['gelu_new, trained'][0]:.4f}", 'BYVIEW': lambda _: e(D['programs']['by view']), 'LONG': lambda _: e(D['programs']['long window']),
        'LINES': lambda _: str(D['programs']['lines'][0]), 'FULL': lambda _: str(D['programs']['lines'][1]), 'T': lambda _: open(H + '/time.txt').read().strip()}
for f in sys.argv[1:]:
    sys.stdout.write(re.sub(r'@@([A-Z]+)(?: (.*?))?@@', lambda m: FILL[m.group(1)](m.group(2)), open(f).read()))
