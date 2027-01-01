"""Prints the given files with @@CODE name@@ (a script of this folder, as it is) and @@OUT name@@ (its real output, run now) filled in."""
import html, os, re, subprocess, sys
H = os.path.dirname(os.path.realpath(__file__)); esc = lambda t: html.escape(t.rstrip('\n'), quote=False)
code = lambda n: re.sub(r'(#[^\n]*)', r'<span class="c">\1</span>', esc(open(f'{H}/{n}').read()))
run = lambda n: esc(subprocess.run([sys.executable, '-B', f'{H}/{n}'], capture_output=True, text=True, check=True).stdout)
for f in sys.argv[1:]: sys.stdout.write(re.sub(r'@@(CODE|OUT) ([\w.]+)@@', lambda m: (code if m[1] == 'CODE' else run)(m[2]), open(f).read()))
