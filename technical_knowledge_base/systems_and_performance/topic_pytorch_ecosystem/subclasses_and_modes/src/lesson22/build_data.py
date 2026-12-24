"""Called by build.sh: prints the given part files with the programs and their recorded output filled in. A name that was not recorded stops the build.
@@CODE f@@ the program code/f.py; @@OUT f@@ what it printed (@@OUT f 1@@: its part 1, counted from 0, between empty lines); @@PART f|a|b@@ the lines of code/f.py from the first that contains a to the next that contains b, moved to the left; @@T@@ the reading time."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l22.json'))
e = lambda s: html.escape(s, quote=False)
code = lambda n: re.sub(r'(?m)(#(?!\\d).*)$', r'<span class="c">\1</span>', e(open(f'{H}/code/{n}.py').read().rstrip('\n')))
def part(n):
    f, a, b = n.split('|'); L = code(f).split('\n'); i = next(k for k, s in enumerate(L) if html.escape(a, quote=False) in s); j = next(k for k in range(i, len(L)) if html.escape(b, quote=False) in L[k]); L = L[i:j + 1]
    d = min(len(s) - len(s.lstrip()) for s in L if s.strip()); return '\n'.join(s[d:] for s in L)
FILL = {'PART': part, 'CODE': code, 'OUT': lambda n: e(D['programs'][n.split()[0]].split('\n\n')[int(n.split()[1])] if ' ' in n else D['programs'][n]), 'T': lambda _: open(H + '/time.txt').read().strip()}
for f in sys.argv[1:]:
    sys.stdout.write(re.sub(r'@@([A-Z]+)(?: ([^@]*?))?@@', lambda m: FILL[m.group(1)](m.group(2)), open(f).read()))
