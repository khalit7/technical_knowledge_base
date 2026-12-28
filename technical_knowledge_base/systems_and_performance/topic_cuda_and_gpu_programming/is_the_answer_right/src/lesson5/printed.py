"""Rule P15: every listing of the page, and every variant that the text describes in words, is built and run as the page prints it.
Cuts the listings out of ../../index.html, writes the programs into the folder given, and prints the commands for run.sh (part "printed")."""
import html, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); B = sys.argv[1]
page = open(H + '/../../index.html').read()
L = [html.unescape(re.sub(r'<[^>]+>', '', m)) for m in re.findall(r'<pre class="ir-code[^"]*">([\s\S]*?)</pre>', page)]
def cut(start): q = [l for l in L if l.lstrip().startswith(start)]; assert len(q) == 1, (start, len(q)); return q[0].strip('\n')
def sw(t, *rs):
    for a, b in rs: assert t.count(a) == 1, (t.count(a), a); t = t.replace(a, b)
    return t
P = {}
test, ce, rmain = cut('#include <cstdio>'), cut('bool close_enough'), cut('int main() {\n  const int most')
# ---- section 1: as printed, and broken on purpose
IF, GO, NE = 'if (i < n) y[i] = x[i] * x[i];', 'square<<<(n + 255) / 256, 256>>>(cx, cy, n);', 'if (y[i] != want) wrong++;'
P.update({'t1': test, 't1_double': sw(test, (IF, 'if (i < n) y[i] = x[i] + x[i];')), 't1_past': sw(test, ('if (i < n)', 'if (i <= n)')), 't1_no_if': sw(test, ('if (i < n) ', '')),
          't1_down': sw(test, ('(n + 255) / 256', 'n / 256')), 't1_1024': sw(test, (GO, 'square<<<n / 1024, 1024>>>(cx, cy, n);')), 't1_nothing': sw(test, (IF, ''))})
# ---- section 3: close_enough in front of main, and its line in step 5
line = cut('if (!close_enough').split('   ')[0]; t3 = sw(test, ('int main', ce + '\n\nint main'), (NE, line)); P['t3'] = t3; P['t3_double'] = sw(t3, (IF, 'if (i < n) y[i] = x[i] + x[i];'))
# ---- section 4: twenty launches around steps 1 to 5
l4 = cut('for (int launch').split('\n'); assert len(l4) == 4 and l4[2].strip().startswith('...') and l4[3] == '}'
head, body = test.split('  // 1. the inputs', 1); body = '  // 1. the inputs' + body; body = body[:body.rindex('}')]
P['t4'] = head + '  ' + l4[0] + '\n' + sw(body, ('for (int i = 0; i < n; i++) x[i] = i * 0.5f;', l4[1].strip())) + '  }\n}'
# ---- section 9: the routine for squares
ro = test[:test.index('int main')] + ce + '\n\n' + rmain; SQ = '  if (i < n) y[i] = x[i] * x[i];'
P.update({'r': ro, 'r_neg': sw(ro, (SQ, '  if (i < n) y[i] = x[i] < 0 && isfinite(x[i]) ? -x[i] * x[i] : x[i] * x[i];')), 'r_big': sw(ro, ('most = 100000 + 256', 'most = 2000000 + 256')), 'r_past': sw(ro, ('if (i < n) y[i]', 'if (i <= n) y[i]')), 'r_no_if': sw(ro, (SQ, '  y[i] = x[i] * x[i];')), 'r_down': sw(ro, ('if (n > 0) square<<<(n + 255) / 256', 'if (n >= 256) square<<<n / 256')),
          'r_double': sw(ro, (SQ, '  if (i < n) y[i] = x[i] + x[i];')), 'r_skip0': sw(ro, (SQ, '  if (i > 0 && i < n) y[i] = x[i] * x[i];'))})
# ---- section 9: the routine for a sum, with the lines of the listing put where their comments say
s = cut('for (int i = 0; i < most; i++) x[i] = 1 + rand() % 5;').split('\n'); assert len(s) == 6
K = open(H + '/add_losses.cu').read(); K = K[K.index('__global__'):].rstrip()
i0, i1 = rmain.index('      for (int i = 0; i < most; i++) {\n'), rmain.index('    }\n    printf(')
sm = rmain[:i0] + ''.join('      ' + l + '\n' for l in s[3:]) + rmain[i1:]
sm = sw(sm, ('      for (int i = 0; i < most; i++) x[i] = rand() % 1000 - 500;   // also negative\n      if (launch == 0) { x[0] = NAN; x[1] = -INFINITY; }\n', '      ' + s[0] + '\n'), ('CHECK(cudaMemset(cy, 0xff, most * sizeof(float)));', s[1]), ('if (n > 0) square<<<(n + 255) / 256, 256>>>(cx, cy, n);', s[2]))
su = test[:test.index('__global__')] + K + '\n\n' + sm; AT, S_ = 'atomicAdd(&sum[0], s[0])', '  s[t] = i < n ? loss[i] : 0;'
P.update({'s': su, 's_no_barrier': sw(su, ('    __syncthreads();\n', '')), 's_race': sw(su, (AT, 'sum[0] += s[0]')), 's_down': sw(su, ('if (n > 0) add_losses<<<(n + 255) / 256', 'if (n >= 256) add_losses<<<n / 256')), 's_no_if': sw(su, (S_, '  s[t] = loss[i];')),
          's_past': sw(su, (S_, '  s[t] = i <= n ? loss[i] : 0;')), 's_no_reset': sw(su, (s[1] + '\n', '\n'), ('  for (int n : {', '  CHECK(cudaMemset(cy, 0, sizeof(float)));\n  for (int n : {')),
          's_nothing': sw(su, ('  if (t == 0) ' + AT + ';\n', '')), 's_nan': sw(su, (s[0], s[0] + '\n      x[0] = NAN;'), ('if (y[0] != want) wrong++;', 'if (n > 0 && !isnan(y[0])) wrong++;')),
          # what the fix list forbids: the special values left in, compared with close_enough
          's_bad_no_barrier': sw(su, ('    __syncthreads();\n', ''), ('int main', ce + '\n\nint main'), (s[0], s[0] + '\n      if (n > 2) { x[0] = NAN; x[1] = -INFINITY; }'), ('if (y[0] != want) wrong++;', 'if (!close_enough(y[0], want, 1e-5f)) wrong++;'))})
# ---- section 7: the puzzle's program with the lines of the two listings
past = open(H + '/past.cu').read(); W = '  if (i <= n) y[i] = x[i] * x[i];'
pf, asr = cut('if (i == n) printf'), cut('if (i <= n) {'); ind = lambda t: '\n'.join('  ' + l for l in t.split('\n'))
P['say'] = sw(past, (W, ind(pf) + '\n' + W)); P['must'] = sw(past, (W, ind(asr)), ('#include <cstdlib>\n', '#include <cstdlib>\n#include <cassert>\n'))
P['must_right'] = sw(P['must'], ('if (i <= n) {', 'if (i < n) {')); P['must_instead'] = sw(past, (W, '  assert(i < n);\n  y[i] = x[i] * x[i];'), ('#include <cstdlib>\n', '#include <cstdlib>\n#include <cassert>\n'))
for n, t in P.items(): open(f'{B}/{n}.cu', 'w').write(t + '\n')
print(*P)
