"""Called by build.sh: prints the given part files with the programs and their recorded output filled in. A name that was not recorded stops the build.
@@CODE f@@ the program code/f.py; @@OUT p@@ what it printed; @@ERR p@@ its error, whole; @@ERRS p@@ the first sentence of it; @@SAY a / b@@ the message D[a][b], first sentence; @@JSON key@@ recorded data for a figure; @@T@@ the reading time."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l10.json')); P = D['programs']
e = lambda s: html.escape(s, quote=False)
code = lambda n: re.sub(r'(?m)(#.*)$', r'<span class="c">\1</span>', e(open(f'{H}/code/{n}.py').read().rstrip('\n')))
first = lambda s: re.split(r'(?<=[.)]\.) Saved|(?<=\.) Saved| Hint', s)[0].strip()
def say(k):
    a, b = k.split(' / '); return e(first(D[a][b]))
FILL = {'CODE': code, 'OUT': lambda n: e(P[n]['out']), 'ERR': lambda n: e(P[n]['error']), 'ERRS': lambda n: e(first(P[n]['error'])), 'SAY': say, 'JSON': lambda k: json.dumps(D[k], separators=(',', ':')),
        'T': lambda _: open(H + '/time.txt').read().strip()}
for f in sys.argv[1:]:
    sys.stdout.write(re.sub(r'@@([A-Z]+)(?: (.*?))?@@', lambda m: FILL[m.group(1)](m.group(2)), open(f).read()))
