"""Build step for the page's HTML parts (arguments: the files, in order; writes to stdout).
$...$ is maths inside a sentence: single letters become italic, _x or _{..} and ^x or ^{..} become sub and superscripts (Reading and header only).
<<10#rg-wd>> links to a lesson's section and reads "lesson 10, section 5"; <<10>> reads "lesson 10"; <<:10#rg-wd>> is short ("section 5"), after another link to the same lesson; <<10#rg-wd|text>> reads "text";
<<title:9>>, <<time:9>> give a lesson's title and "35 min, plus 5 in closed asides". A lesson without an id in lessons.json (no page in pages.json yet) is named without a link.
__COURSE__ and __REAL__ are the generated tables of sections 1 and 7 (course_rows.py). Ids, titles, minutes and section numbers: lessons.json."""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); LS = json.load(open(os.path.join(H, 'lessons.json')))
vh = lambda s: f'<span class="vh">{s}</span>'
def letters(s):
    return re.sub(r'(<[^>]*>|&\w+;)|(?<![A-Za-z])([A-Za-zα-ωΑ-Ω])(?![A-Za-z])', lambda m: m.group(1) or f'<i>{m.group(2)}</i>', s)
def scripts(s):
    def one(m):
        t = m.group(2) if m.group(2) is not None else m.group(3); tag = 'sub' if m.group(1) == '_' else 'sup'
        return f'<{tag}>{vh("(") + t + vh(")") if re.search(r"[ =/+−]", t) else t}</{tag}>'
    return re.sub(r'([_^])(?:\{([^{}]*)\}|([A-Za-z0-9]))', one, s)
def lesson(m):
    short, n, a, t = m.group(1), m.group(2), m.group(3) or '', m.group(4); L = LS[n]
    if a and not t:
        k = L['sections'].get(a[1:]); assert k, f'no section number for {m.group(0)}'
        t = f'section {k[0]}' if short else f'lesson {n}, section {k[0]}'
    t = t or ('' if short else 'lesson ') + n
    return '{{' + t + '|n:' + L['id'] + a + '}}' if L['id'] else t
def links(s):
    s = re.sub(r'<<title:(\d+)>>', lambda m: LS[m[1]]['title'], s)
    s = re.sub(r'<<time:(\d+)>>', lambda m: f'{LS[m[1]]["minutes"]} min, plus {LS[m[1]]["extra"]} in closed asides', s)
    return re.sub(r'<<(:?)(\d+)(#[\w-]+)?(?:\|([^>]+))?>>', lesson, s)
NUM = r'−?[\d.,]*\d'
keep = lambda t: re.sub(rf'(?<![\d.])({NUM}) (×) (?={NUM})', '\\1&nbsp;\\2&nbsp;', t)
for f in sys.argv[1:]:
    s = open(f).read(); adv = '30_tab_adv' in f
    if '__COURSE__' in s or '__REAL__' in s:
        import course_rows as C
        s = s.replace('__COURSE__', C.course()).replace('__REAL__', C.real())
    s = links(s)
    if not adv:
        s = re.sub(r'\$([^$\n]+)\$', lambda m: '<span class="m">' + letters(scripts(m.group(1))) + '</span>', s)
        s = ''.join(t if t.startswith('<') else keep(t) for t in re.split(r'(<style.*?</style>|<code.*?</code>|<[^>]*>)', s, flags=re.S))
        # a table that turns into blocks on a phone: each cell gets its column's name
        def heads(m):
            t = m[0]; hs = [re.sub('<[^>]+>', '', x) for x in re.findall(r'<th[^>]*>(.*?)</th>', t[:t.index('</thead>')], re.S)]
            def row(r):
                i = iter(range(99))
                def cell(c):
                    k = next(i); return c[0] if k == 0 or 'colspan' in c[0] or k >= len(hs) else c[0].replace('<td', f'<td data-h="{hs[k]}"', 1)
                return re.sub(r'<td\b[^>]*>', cell, r[0])
            return re.sub(r'<tr\b.*?</tr>', row, t, flags=re.S)
        s = re.sub(r'<table class="[^"]*\bmm-r\b.*?</table>', heads, s, flags=re.S)
    assert '<<' not in s, re.findall(r'<<.{0,40}', s)
    sys.stdout.write(s)
