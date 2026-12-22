"""Build step for this lesson's own HTML parts (the Advanced tab's older parts are LaTeX and skip it).
$...$ is maths inside a sentence, <p class="fl-eq"> a formula on its own line: a letter that stands alone is set in italics, also after ∂.
[[top//bottom]] is a stacked fraction that reads and copies as (top) / (bottom)."""
import re, sys


def letters(s):
    return ''.join(t if t.startswith('<') or t.startswith('&') else re.sub(r"(?<![A-Za-z'])([A-Za-z])(?![A-Za-z])", r'<i>\1</i>', t) for t in re.split(r'(<[^>]*>|&\w+;)', s))


def frac(s):
    return re.sub(r'\[\[(.+?)//(.+?)\]\]', r'<span class="fr"><span class="nu">\1<span class="vh"> / (</span></span><span class="de">\2<span class="vh">)</span></span></span>', s)


out = []
for i, t in enumerate(re.split(r'(<pre.*?</pre>|<style.*?</style>)', sys.stdin.read(), flags=re.S)):
    if i % 2 == 0:
        t = re.sub(r'\$([^$\n]+)\$', lambda m: '<span class="m">' + letters(m[1]) + '</span>', t)
        t = re.sub(r'(<p class="fl-eq">)(.*?)(</p>)', lambda m: m[1] + letters(m[2]) + m[3], t)
        assert '$' not in t, t[max(0, t.find('$') - 80):t.find('$') + 80]
        t = frac(t)
    out.append(t)
sys.stdout.write(''.join(out))
