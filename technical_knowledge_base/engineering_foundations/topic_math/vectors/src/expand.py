"""Build step for the HTML parts: $...$ is maths inside a sentence, and <p class="vc-eq"> a formula on its own line. In both, a letter that stands alone is set in italics."""
import json, os, re, sys


def letters(s):
    return ''.join(t if t.startswith('<') or t.startswith('&') else re.sub(r"(?<![A-Za-zθ'])([A-Za-zθ])(?![A-Za-z])", r'<i>\1</i>', t) for t in re.split(r'(<[^>]*>|&\w+;)', s))


s = sys.stdin.read()
N = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out/numbers.json')))
s = s.replace('@@CAT3@@', ', '.join(f'{v:.3f}'.replace('-', '−') for v in N['cat_first_three']))   # typed by hand once, and wrong
assert '@@' not in s
out = []
for i, t in enumerate(re.split(r'(<pre.*?</pre>|<style.*?</style>)', s, flags=re.S)):
    if i % 2 == 0:
        t = re.sub(r'\$([^$\n]+)\$', lambda m: '<span class="m">' + letters(m[1]) + '</span>', t)
        t = re.sub(r'(<p class="vc-eq">)(.*?)(</p>)', lambda m: m[1] + letters(m[2]) + m[3], t)
        assert '$' not in t, t[max(0, t.find('$') - 80):t.find('$') + 80]
    out.append(t)
sys.stdout.write(''.join(out))
