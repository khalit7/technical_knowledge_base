"""Cuts the listings out of the BUILT page and checks that they run as printed: each kernel replaces its namesake in three.cu, the two loops of section 7 replace those of gaps.cu, and both programs are built and run.
usage: python3 printed.py <folder outside the repository>   (run the two programs with the card's lock: card <folder>/printed, card <folder>/printed_gaps)"""
import html, os, re, subprocess, sys
H = os.path.dirname(os.path.realpath(__file__)); D = sys.argv[1]; os.makedirs(D, exist_ok=True); assert not os.path.realpath(D).startswith(os.path.realpath(H + '/../../../../../..'))
page = open(H + '/../../index.html').read(); L = [html.unescape(re.sub('<[^>]+>', '', x)) for x in re.findall(r'<pre class="wk-code">([\s\S]*?)</pre>', page)]; s = open(H + '/three.cu').read(); used = 0
for l in L:
    m = re.match(r'__global__ void (\w+)\(', l)
    if m: i = s.index(f'__global__ void {m[1]}('); j = s.index('\n}\n', i) + 2; s = s[:i] + l.rstrip('\n') + s[j:]; used += 1
assert used == 5, used
open(D + '/printed.cu', 'w').write(s)
g = open(H + '/gaps.cu').read(); two = next(l for l in L if l.startswith('// slow')); slow, cured = two.split('// repaired')
i = g.index('      if (!cured) prepare'); j = g.index('      CHECK(cudaDeviceSynchronize());', i); j = g.index('\n', j) + 1
g = g[:i] + 'if (!cured) {\n' + slow + '\n} else {\n' + cured + '\n}\n' + g[j:]; open(D + '/printed_gaps.cu', 'w').write(g)
for n in ('printed', 'printed_gaps'): subprocess.run(['nvcc', '-arch=sm_120', f'{D}/{n}.cu', '-o', f'{D}/{n}'], check=True); print('built', n)
