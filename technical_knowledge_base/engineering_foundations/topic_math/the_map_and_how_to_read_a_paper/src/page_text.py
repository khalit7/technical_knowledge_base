"""Build step for the page's HTML parts (arguments: the files, in order; writes to stdout).
$...$ is maths inside a sentence, $$...$$ a line of its own: single letters become italic, _x or _{..} and ^x or ^{..} become sub and superscripts.
<<10#gd-top>> links to a lesson's section and reads "lesson 10, section 5"; <<10>> reads "lesson 10"; <<:10#gd-top>> is short ("10, section 5"); <<10#gd-top|text>> reads "text".
Ids, folders and section numbers: lessons.json."""
import json, os, re, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); LS = json.load(open(os.path.join(H, 'lessons.json')))
vh = lambda s: f'<span class="vh">{s}</span>'
def letters(s):                                             # italic for one-letter names, outside tags and entities
    return re.sub(r'(<[^>]*>|&\w+;)|(?<![A-Za-z])([A-Za-zα-ωΑ-Ω])(?![A-Za-z])', lambda m: m.group(1) or f'<i>{m.group(2)}</i>', s)
def scripts(s):
    def one(m):
        t = m.group(2) if m.group(2) is not None else m.group(3)
        tag = 'sub' if m.group(1) == '_' else 'sup'
        return f'<{tag}>{vh("(") + t + vh(")") if re.search(r"[ =/+−]", t) else t}</{tag}>'
    return re.sub(r'([_^])(?:\{([^{}]*)\}|([A-Za-z0-9]))', one, s)
maths = lambda s: letters(scripts(scripts(s.replace('→', '<span class="ar">→</span>'))))
def lesson(m):
    short, n, a, t = m.group(1), m.group(2), m.group(3) or '', m.group(4); L = LS[n]
    if a and not t:
        k = L['sections'].get(a[1:]); assert k, f'no section number for {m.group(0)}'
        t = f'{"" if short else "lesson "}{n}, section {k}'
    return '{{' + (t or ('' if short else 'lesson ') + n) + '|n:' + L['id'] + a + '}}'
s = ''.join(open(f).read() for f in sys.argv[1:])
if '__COURSE__' in s: s = s.replace('__COURSE__', subprocess.check_output([sys.executable, '-B', os.path.join(H, 'course_rows.py')], text=True))
s = re.sub(r'<<:(\d+)(#[\w-]+)>>(?=(?:,| and| to) <<[^>]*\|\d+>>)', lambda m: f'<<{m[1]}{m[2]}|{m[1]}, sections {LS[m[1]]["sections"][m[2][1:]]}>>', s)      # several sections of one lesson
s = re.sub(r'<<(:?)(\d+)(#[\w-]+)?(?:\|([^>]+))?>>', lesson, s)
s = re.sub(r'\$\$(.+?)\$\$', lambda m: '<p class="pz-eq">' + maths(m.group(1)) + '</p>', s)
s = re.sub(r'\$([^$\n]+)\$', lambda m: '<span class="m">' + maths(m.group(1)) + '</span>', s)
NUM = r'−?[\d.,]*\d'
keep = lambda t: re.sub(rf'(?<![\d.])({NUM}) (×) (?={NUM})', '\\1&nbsp;\\2&nbsp;', re.sub(r'\((?:−?[\d.]+, ){1,2}−?[\d.]+\)', lambda m: m.group(0).replace(' ', '&nbsp;'), t))
s = ''.join(t if t.startswith(('<', '\\[', '\\(')) else keep(t) for t in re.split(r'(<code.*?</code>|\\\[.*?\\\]|\\\(.*?\\\)|<[^>]*>)', s, flags=re.S))     # points and products do not break across lines
sys.stdout.write(s)
