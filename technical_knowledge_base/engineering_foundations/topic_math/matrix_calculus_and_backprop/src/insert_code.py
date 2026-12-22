"""Build step: put the code of build_it.py and its real output (out/build_it.txt) into the page. Reads the page on stdin."""
import html, os, re, sys
H = os.path.dirname(os.path.abspath(__file__))
code = re.split(r'# --- \d+\n', open(os.path.join(H, 'build_it.py')).read())[1:]
o = open(os.path.join(H, 'out/build_it.txt')).read().splitlines()
cut = [0, 0, 3, 4, 4, 8, 11, 15, 21, 25]                                # last output line of each block (blocks 1 and 4 print nothing)
outs = [o[a:b] for a, b in zip(cut, cut[1:])]
assert len(outs) == len(code) and len(o) == cut[-1], (len(outs), len(code), len(o))


def show(c):
    return '\n'.join(re.sub(r'(#.*)$', r'<span class="c">\1</span>', l) for l in html.escape(c.rstrip(), quote=False).split('\n'))


s = sys.stdin.read()
for i, c in enumerate(code):
    for k, body in (('code', show(c)), ('out', html.escape('\n'.join(outs[i]), quote=False))):
        if k == 'out' and not outs[i]:
            continue
        s, n = re.subn(rf'(<pre [^>]*data-{k}="{i + 1}">)(</pre>)', lambda m: m.group(1) + body + m.group(2), s)
        assert n == 1, (k, i + 1, n)
sys.stdout.write(s)
