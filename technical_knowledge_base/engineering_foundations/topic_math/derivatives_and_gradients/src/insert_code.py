"""Build step: put the code of build_it.py and its real output (out/build_it.txt) into the page. Reads the page on stdin."""
import html, os, re, sys
H = os.path.dirname(os.path.abspath(__file__))
code = re.split(r'# --- \d+\n', open(os.path.join(H, 'build_it.py')).read())[1:]
out = open(os.path.join(H, 'out/build_it.txt')).read().splitlines()
outs = [[], out[:4], out[4:5], out[5:6], out[6:18], out[18:]]       # lines printed by each block (the first prints nothing)


def show(c):
    return '\n'.join(re.sub(r'(#.*)$', r'<span class="c">\1</span>', l) for l in html.escape(c.rstrip(), quote=False).split('\n'))


s = sys.stdin.read()
for i in range(len(code)):
    for k, body in (('code', show(code[i])), ('out', html.escape('\n'.join(outs[i]), quote=False))):
        if k == 'out' and not outs[i]:
            continue
        s, n = re.subn(rf'(<pre [^>]*data-{k}="{i + 1}">)(</pre>)', lambda m: m.group(1) + body + m.group(2), s)
        assert n == 1, (k, i)
sys.stdout.write(s)
