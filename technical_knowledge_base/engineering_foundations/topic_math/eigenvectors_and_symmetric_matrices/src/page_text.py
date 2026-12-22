"""Build step for the page's HTML parts (arguments: the files, in order; writes to stdout).
$...$ is maths inside a sentence, $$...$$ a line of its own: single letters become italic, _x or _{..} and ^x or ^{..} become sub and superscripts.
[m 2 1; 0 1] is a small matrix (hidden brackets and commas make it read as [(2, 1), (0, 1)] when flattened).
<pre data-code="b1"></pre> and data-out get block 1 of build_it.py (s1, s2: steps.py) and its real output, from out/blocks.json."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__))
B = json.load(open(os.path.join(H, 'out/blocks.json')))
TIMES = json.load(open(os.path.join(H, 'out/times.json')))              # reading minutes, from html_utils/audit_pages.mjs
CUT = json.load(open(os.path.join(H, 'out/numbers.json')))['cut']
vh = lambda s: f'<span class="vh">{s}</span>'


def letters(s):                                             # italic for one-letter names and products such as ad, outside tags and entities
    return re.sub(r'(<[^>]*>|&\w+;)|(?<![A-Za-z])([A-Za-zα-ωΑ-Ω]|[a-d]{2})(?![A-Za-z])', lambda m: m.group(1) or f'<i>{m.group(2)}</i>', s)


def scripts(s):
    def one(m):
        t = m.group(2) if m.group(2) is not None else m.group(3)
        t = f'<i>{t}</i>' if re.fullmatch('[a-z]{2}', t) else t
        tag = 'sub' if m.group(1) == '_' else 'sup'
        return f'<{tag}>{vh("(") + t + vh(")") if re.search(r"[ =/+−]", t) else t}</{tag}>'
    return re.sub(r'([_^])(?:\{([^{}]*)\}|([A-Za-z0-9]))', one, s)


def small(m):
    rows = [r.split() for r in m.group(1).split(';')]
    n = len(rows) - 1
    return '<span class="eg-m">' + ''.join('<span class="r">' + vh('(' if i else '[(') + vh(', ').join(f'<span class="e">{c}</span>' for c in r) + vh(')]' if i == n else '), ') + '</span>' for i, r in enumerate(rows)) + '</span>'


def maths(s):
    s = s.replace('→', '<span class="ar">→</span>')
    return letters(re.sub(r'\[m ([^\]]+)\]', small, scripts(s)))


def code(c):
    return '\n'.join(re.sub(r'(#.*)$', r'<span class="c">\1</span>', l) for l in html.escape(c.rstrip(), quote=False).split('\n'))


def cut_rows():                                             # the Advanced table: directions kept, variance held, loss
    import statistics as st
    f = lambda v: f'<td class="n">{v}</td>'
    return '\n'.join('<tr>' + f(k) + f(f"{c['loss']:.3f}") + f(f"{st.median(c['random_loss']):.3f}; {min(c['random_loss']):.3f} to {max(c['random_loss']):.3f}") + f(f"{c['said_loss']:.3f}") + '</tr>' for k, c in CUT.items() if k != 'whole')


s = ''.join(open(f).read() for f in sys.argv[1:])
s = s.replace('@@CUT', cut_rows())
for k, v in TIMES.items(): s = s.replace('@@' + k, str(v))
s = re.sub(r'\$\$(.+?)\$\$', lambda m: '<p class="eg-eq">' + maths(m.group(1)) + '</p>', s)
s = re.sub(r'\$([^$\n]+)\$', lambda m: '<span class="m">' + maths(m.group(1)) + '</span>', s)
NUM = r'−?[\d.,]*\d'
keep = lambda t: re.sub(rf'(?<![\d.])({NUM}|[mdn]) (×) (?={NUM}|[mdn]\b)', '\\1&nbsp;\\2&nbsp;', re.sub(rf'\((?:−?[\d.]+, ){{1,2}}−?[\d.]+\)', lambda m: m.group(0).replace(' ', '&nbsp;'), t))
alpha = lambda t: re.sub('(?<![A-Za-z])α', '<i>α</i>', t)             # the ridge strength is italic wherever it stands
s = ''.join(t if t.startswith('<') else alpha(keep(t)) for t in re.split(r'(<code.*?</code>|<pre.*?</pre>|<[^>]*>)', s, flags=re.S))     # points and sizes do not break across lines
for k, b in B.items():
    for what, body in (('code', code(b['code'])), ('out', html.escape(b['out'].rstrip('\n'), quote=False))):
        s = re.sub(rf'(<pre [^>]*data-{what}="{k}">)(</pre>)', lambda m: m.group(1) + body + m.group(2), s)
assert not re.search(r'<pre [^>]*data-(code|out)="[^"]*"></pre>', s), 'an empty code block'
sys.stdout.write(s)
