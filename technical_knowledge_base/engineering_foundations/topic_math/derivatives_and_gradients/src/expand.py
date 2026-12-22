"""Build step for the HTML parts: $...$ is maths inside a sentence, and <p class="dg-eq"> a formula on its own line. In both, a letter that stands alone is set in italics, also after d or ∂ (dw, ∂L)."""
import re, sys


def letters(s):
    s = ''.join(t if t.startswith('<') or t.startswith('&') else re.sub(r"(?<![A-Za-zθη'])([A-Za-zθη])(?![A-Za-zθη])", r'<i>\1</i>', t) for t in re.split(r'(<[^>]*>|&\w+;)', s))
    return re.sub(r'(?<![A-Za-z<\/])d([wfuv])(?![A-Za-z])', r'd<i>\1</i>', s)


s = sys.stdin.read()
out = []
for i, t in enumerate(re.split(r'(<pre.*?</pre>|<style.*?</style>)', s, flags=re.S)):
    if i % 2 == 0:
        t = re.sub(r'\$([^$\n]+)\$', lambda m: '<span class="m">' + letters(m[1]) + '</span>', t)
        t = re.sub(r'(<p class="dg-eq">)(.*?)(</p>)', lambda m: m[1] + letters(m[2]) + m[3], t)
        assert '$' not in t, t[max(0, t.find('$') - 80):t.find('$') + 80]
    out.append(t)
sys.stdout.write(''.join(out))
