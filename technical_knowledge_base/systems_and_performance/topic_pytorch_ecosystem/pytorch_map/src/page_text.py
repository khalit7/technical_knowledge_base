"""Build step for the page's HTML parts (arguments: the files, in order; writes to stdout).
<<10#ia-count>> links to a lesson's section and reads "lesson 10, section 4"; <<10>> reads "lesson 10"; <<:10#ia-count>> is short ("section 4"); <<10#ia-count|text>> reads "text"; <<title:9>> gives a lesson's title. A lesson without an id in lessons.json is named without a link.
__COURSE__ is the generated table of all lessons; @@CODE f@@ and @@OUT f@@ put in a program or a recorded output from lesson25/. In a table of class pm-r every cell gets its column's name, so that rows can become blocks on a phone."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); LS = json.load(open(os.path.join(H, 'lessons.json')))
esc = lambda s: html.escape(s, quote=False)
W = open(H + '/../../src/world/world_draw.js').read()
PARTS = [(n, json.loads('[' + l + ']')) for n, l in re.findall(r'\{n:\d,name:"([^"]*)".*?lessons:\[([\d, ]*)\]', W)]
QUESTION = {n: q for n, q in re.findall(r'\{n:(\d+),title:"[^"]*",question:"([^"]*)"', W)}
def page(n):      # a block that is not a section of the Reading tab: its id must stand in the lesson's page
    from mk_lessons import T, FOLDERS
    return open(os.path.join(T, FOLDERS[int(n)], 'index.html')).read()
def lesson(m):
    short, n, a, t = m.group(1), m.group(2), m.group(3) or '', m.group(4); L = LS[n]
    if a:
        if a[1:] not in L['sections']: assert f'id="{a[1:]}"' in page(n) and t, f'no such section: {m.group(0)}'
        k = L['sections'].get(a[1:], [None])[0]
        if not t: t = (f'section {k}' if short else f'lesson {n}, section {k}') if k else f'lesson {n}'
    t = t or ('' if short else 'lesson ') + n
    return '{{' + t + '|n:' + L['id'] + a + '}}' if L['id'] else t
def links(s):
    s = re.sub(r'<<title:(\d+)>>', lambda m: esc(LS[m[1]]['title']), s)
    return re.sub(r'<<(:?)(\d+)(#[\w-]+)?(?:\|([^>]+))?>>', lesson, s)
def course():
    out = []
    for i, (name, ls) in enumerate(PARTS, 1):
        out.append(f'<tr class="pt" style="--pc:var(--c{i})"><td colspan="3"><b class="pm-n">{i}</b>{esc(name)}</td></tr>')
        for l in ls:
            L = LS[str(l)]; t = 'The course from the beginning' if l == 0 else esc(L['title'])
            out.append(f'<tr><td><<{l}|{l} {t}>> <span class="small mute">{L["minutes"]} min</span></td><td>{esc(QUESTION[str(l)])}</td><td class="sl">{esc(L["slogan"])}</td></tr>')
    return '\n'.join(out)
def heads(m):
    t = m[0]; hs = [re.sub('<[^>]+>', '', x) for x in re.findall(r'<th[^>]*>(.*?)</th>', t[:t.index('</thead>')], re.S)]
    def row(r):
        i = iter(range(99))
        def cell(c):
            k = next(i); return c[0] if k == 0 or 'colspan' in c[0] or k >= len(hs) else c[0].replace('<td', f'<td data-h="{hs[k]}"', 1)
        return re.sub(r'<td\b[^>]*>', cell, r[0])
    return re.sub(r'<tr\b.*?</tr>', row, t, flags=re.S)
if __name__ == '__main__':
    for f in sys.argv[1:]:
        s = open(f).read()
        if '__COURSE__' in s: s = s.replace('__COURSE__', course())
        s = re.sub(r'@@(CODE|OUT) ([\w.]+)@@', lambda m: esc(open(f'{H}/lesson25/{m[2]}').read().rstrip()), s)
        s = links(s); s = re.sub(r'<table class="[^"]*\bpm-r\b.*?</table>', heads, s, flags=re.S)
        assert '<<' not in s, re.findall(r'<<.{0,40}', s)
        sys.stdout.write(s)
