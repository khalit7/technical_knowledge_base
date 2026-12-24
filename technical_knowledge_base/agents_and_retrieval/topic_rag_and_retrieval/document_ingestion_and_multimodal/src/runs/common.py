"""Shared by the parsing runs of lesson 10: paths, number and word rules, reading tables out of a parser's output."""
import difflib, json, os, re, unicodedata, html
from html.parser import HTMLParser
ROOT = os.path.expanduser(os.environ.get('RAGL10', '~/kb_data/rag/l10')); HERE = os.path.dirname(os.path.abspath(__file__))
def path(*p): return os.path.join(ROOT, *p)
def load(p): return json.load(open(path(p)))
def save(p, v): os.makedirs(os.path.dirname(path(p)) or '.', exist_ok=True); json.dump(v, open(path(p), 'w'), ensure_ascii=False, indent=0)
READERS = ['pypdf', 'pdfplumber', 'docling', 'lighton', 'qwen']; VERSIONS = ['digital', 'scan']

def norm(s):
    """One spelling for the same thing: ligatures, dashes and minus signs, thin spaces, the raised decimal point, LaTeX and HTML dressing."""
    s = html.unescape(s); s = re.sub(r'<br\s*/?>', ' ', s); s = re.sub(r'</?(sup|sub|b|i|strong|em|u|p|span)\b[^>]*>', '', s)
    s = re.sub(r'\\(mathrm|text|textbf|textit|mathbf|mathit|operatorname|mbox)\s*\{([^{}]*)\}', r'\2', s)
    for a, b in ((r'\pm', '±'), (r'\times', '×'), (r'\leq', '≤'), (r'\geq', '≥'), (r'\le', '≤'), (r'\ge', '≥'), (r'\mu', 'μ'), (r'\%', '%'), (r'\beta', 'β'), (r'\alpha', 'α'), (r'\gamma', 'γ'), (r'\sim', '~'), ('$', ''), ('**', ''), ('\\_', '_'), ('\\', '')): s = s.replace(a, b)
    s = unicodedata.normalize('NFKC', s)
    s = re.sub('[\u2010-\u2015\u2212\ufe63\uff0d]', '-', s); s = s.replace('\u00b7', '.').replace('\u2219', '.').replace('\u22c5', '.').replace('\u03bc', 'µ')
    return re.sub(r'\s+', ' ', s).strip()
def words(s): return re.findall(r'[^\W_]+', norm(s).lower())
NUM = re.compile(r'\d+(?:[.,]\d+)*')
def numbers(s):
    """The numbers of a text in order, a minus kept only where it cannot be a range or a hyphen; 1,234 = 1234."""
    s = norm(s); out = []
    for m in NUM.finditer(s):
        x = m.group().rstrip('.,'); x = re.sub(r',(?=\d{3}(\D|$))', '', x); before = s[:m.start()].rstrip(' ')
        neg = before.endswith('-') and not re.search(r'[\w)%]\s*-$', before)
        out.append(('-' if neg else '') + x)
    return out

class _T(HTMLParser):
    def __init__(self): super().__init__(convert_charrefs=True); self.tables, self.t, self.c = [], None, None
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'table': self.t = []
        elif self.t is not None and tag == 'tr': self.t.append([])
        elif self.t is not None and tag in ('td', 'th'):
            if not self.t: self.t.append([])
            n = lambda k: max(1, min(60, int(re.sub(r'\D', '', a.get(k) or '1') or 1)))
            self.c = ['', n('rowspan'), n('colspan')]; self.t[-1].append(self.c)
        elif tag == 'br' and self.c is not None: self.c[0] += ' '
    def handle_endtag(self, tag):
        if tag in ('td', 'th'): self.c = None
        elif tag == 'table' and self.t is not None: self.tables.append(fill(self.t)); self.t = None; self.c = None
    def handle_data(self, d):
        if self.c is not None: self.c[0] += d
def fill(rows):
    """Rows of (text, rowspan, colspan) to a full grid: a spanning cell's text stands in every place it covers."""
    g = {}; h = len(rows)
    for r, row in enumerate(rows):
        c = 0
        for text, rs, cs in row:
            while (r, c) in g: c += 1
            for i in range(rs):
                for j in range(cs):
                    if r + i < h: g[(r + i, c + j)] = re.sub(r'\s+', ' ', text).strip()
            c += cs
    w = max((c for _, c in g), default=-1) + 1
    return [[g.get((r, c), '') for c in range(w)] for r in range(h)]
def latex(t):
    """The grid of one LaTeX tabular: rows end with two backslashes, cells are parted by &, a multicolumn cell is repeated over its columns."""
    rows = []
    for r in re.split(r'\\\\(?:\[[^\]]*\])?', t):
        r = re.sub(r'\\(hline|toprule|midrule|bottomrule|quad|qquad)\b|\\(cline|cmidrule)(\([^)]*\))?\{[^}]*\}', ' ', r); out = []
        if not r.strip(): continue
        for c in re.split(r'(?<!\\)&', r):
            m = re.match(r'\s*\\multicolumn\{(\d+)\}\{[^}]*\}\{(.*)\}\s*$', c, re.S); n = min(int(m[1]), 40) if m else 1; c = m[2] if m else c
            for _ in range(3): c = re.sub(r'\\(?:textbf|textit|text|mathrm|mathbf|multirow\{[^}]*\}\{[^}]*\}|shortstack(?:\[[^\]]*\])?|makecell(?:\[[^\]]*\])?)\{([^{}]*)\}', r'\1', c)
            out += [re.sub(r'\\([%&#$_])', r'\1', c).replace('$', '').strip()] * n
        rows.append(out)
    w = max(map(len, rows), default=0); return [r + [''] * (w - len(r)) for r in rows]
def tables(text):
    """Every table in a parser's output, HTML, Markdown pipes or LaTeX, as grids."""
    p = _T()
    try: p.feed(text); 
    except Exception: pass
    if p.t: p.tables.append(fill(p.t))                                    # a table cut off by the length limit
    out = p.tables; block = []
    out += [latex(m[1]) for m in re.finditer(r'\\begin\{tabular\*?\}(?:\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\})?(.*?)(?:\\end\{tabular\*?\}|\Z)', text, re.S)]
    for l in re.sub(r'<table.*?(</table>|$)', '', text, flags=re.S).split('\n') + ['']:
        if l.strip().startswith('|'): block.append([c.strip() for c in re.split(r'(?<!\\)\|', l.strip().strip('|'))])
        elif block:
            rows = [r for r in block if not all(re.fullmatch(r':?-+:?', c) for c in r if c)]; w = max(map(len, rows), default=0)
            out.append([r + [''] * (w - len(r)) for r in rows]); block = []
    return out
def cell_kept(grids, q):
    """The value stands in a row that holds the row label, under a header that holds the column's own words (8 of 10 or more)."""
    lab, col, val = set(words(q['row'])), set(words(q['col'])), numbers(q['value'])
    near = lambda w, got: w in got or (len(w) > 2 and any(g[:-1] == w for g in got))                 # a note mark stuck to a word (netsb) is not a lost word
    has = lambda need, got: sum(near(w, set(got)) for w in need) >= .8 * len(need)
    sq = lambda t: ''.join(words(t)); L, C = sq(q['row']), sq(q['col'])                              # the same label with its spaces elsewhere, or one letter misread, is still the label
    same = lambda a, b: len(a) > 3 and (a in b or difflib.SequenceMatcher(None, a, b, autojunk=False).ratio() >= .8)
    for g in grids:
        for r, row in enumerate(g):
            for c, x in enumerate(row):
                if numbers(x) == val and (has(lab, words(' '.join(row[:c]))) or same(L, sq(' '.join(row[:c])))) and (has(col, words(' '.join(g[i][c] for i in range(r)))) or same(C, sq(' '.join(g[i][c] for i in range(r) if not numbers(g[i][c]) or i < 2)))): return True
    return False
def shingles(ws, n=3): return [tuple(ws[i:i + n]) for i in range(len(ws) - n + 1)]
def coverage(par, page_set):
    s = shingles(words(par)); return sum(x in page_set for x in s) / len(s) if s else 0
