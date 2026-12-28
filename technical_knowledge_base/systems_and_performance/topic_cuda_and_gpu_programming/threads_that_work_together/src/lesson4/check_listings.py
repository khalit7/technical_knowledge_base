"""P15: every listing of the built page is cut out of it, built and run as printed, and so are the variants that the text describes in words. Run by run.sh (needs the card): python3 lesson4/check_listings.py <build folder>
writes the programs and l.sh into the build folder; the results go to out/listings.txt"""
import html, re, subprocess, sys, os
B = sys.argv[1]; page = open(os.path.dirname(os.path.realpath(__file__)) + '/../../index.html').read()
L = [html.unescape(re.sub(r'<[^>]+>', '', x)) for x in re.findall(r'<pre class="ag-code[^"]*">([\s\S]*?)</pre>', page)]
def get(*w): r = [x for x in L if all(k in x for k in w)]; assert len(r) >= 1, w; return r[0].rstrip()
whole = lambda k: get('int main() {', k); race, right = whole('mean_race' if any('mean_race' in x and 'int main' in x for x in L) else 'WRONG on purpose: many'), whole('makes its own sum')
def rep(s, a, b): assert s.count(a) == 1, a; return s.replace(a, b)
code = lambda s: re.sub(r'(?m)^// WRONG.*\n', '', s)
inline = [html.unescape(re.sub(r'<[^>]+>', '', x)) for x in re.findall(r'<code>([\s\S]*?)</code>', page)]
def word(x): assert x in inline or any(x in l for l in L), x; return x
ADD = '    if (t < half) s[t] += s[t + half];'; LOOP = get('for (int half', '__syncthreads') if False else [x for x in L if x.startswith('for (int half') and 'if (t < half) s[t]' in x][0]; WRONGLOOP = code([x for x in L if 'if (t < half) {\n    __syncthreads' in x][0])
ind = lambda s: '\n'.join('  ' + l for l in s.rstrip().split('\n')); LAST = '  ' + word('if (t == 0) atomicAdd(&sum[0], s[0]);'); rl = ind(LOOP); assert rl in right
progs = {'race as printed': race, 'race with the line of section 2': rep(race, 'if (i < n) sum[0] += loss[i];', get('atomicAdd(&sum[0], loss[i])')), 'right as printed': right,
 'right without its barrier (Your turn)': rep(right, '    __syncthreads();\n', ''), 'right with += in the last line (section 6)': rep(right, 'if (t == 0) atomicAdd(&sum[0], s[0]);', word('if (t == 0) sum[0] += s[0];')),
 'right with fmaxf (sum of 4,096 largest losses, 22528)': rep(right, ADD.strip(), word('if (t < half) s[t] = fmaxf(s[t], s[t + half]);')),
 'right with the barrier inside the if (section 7)': right.replace(rl, ind(WRONGLOOP)), 'the same, one more barrier before the last line': rep(right.replace(rl, ind(WRONGLOOP)), LAST, '  __syncthreads();\n' + LAST), 'the same, one more barrier behind the last line': rep(right.replace(rl, ind(WRONGLOOP)), LAST, LAST + '\n  __syncthreads();'),
 'right with return at the top, 1,000,000 losses': rep(rep(right, 's[t] = i < n ? loss[i] : 0;', word('if (i >= n) return;') + '\n  s[t] = loss[i];'), 'n = 1048576', 'n = 1000000')}
second = rep(right, 'int main() {', '// section 8: the second launch\n__global__ void subtract_mean(const float* loss, const float* sum, float* out, int n) { int i = blockIdx.x * blockDim.x + threadIdx.x; if (i < n) out[i] = loss[i] - sum[0] / n; }\n\nint main() {')
second = re.sub(r'(  add_losses<<<[^\n]*\n)', r'  float* cout; CHECK(cudaMalloc(&cout, n * sizeof(float)));\n\1  subtract_mean<<<(n + 255) / 256, 256>>>(closs, csum, cout, n);\n', second)
progs['second launch (section 8)'] = rep(second, '  CHECK(cudaFree(closs));', '  static float d[n]; CHECK(cudaMemcpy(d, cout, n * sizeof(float), cudaMemcpyDeviceToHost)); int bad = 0; for (int i = 0; i < n; i++) bad += d[i] != loss[i] - right / n; printf("differences wrong: %d\\n", bad);\n  CHECK(cudaFree(closs));')
assert progs['right with the barrier inside the if (section 7)'] != right
src = {}; here = os.path.dirname(os.path.realpath(__file__))
def swap(f, *kernels):   # the program of the folder with its kernels taken from the page
    s = open(f'{here}/{f}').read()
    for k in kernels: t = code(get('void ' + k + '(')); m = re.search(r'^__global__ void ' + k + r'\([\s\S]*?^\}', s, re.M); s = s[:m.start()] + re.search(r'^__global__[\s\S]*', t, re.M)[0] + s[m.end():]
    return s.replace('"../../../src/world/kit.h"', f'"{here}/../../../src/world/kit.h"')
progs['hang.cu'] = swap('hang.cu', 'sum_and_difference', 'sum_and_difference_cured', 'wait_for_next'); progs['probe.cu'] = swap('probe.cu', 'add_pairs'); progs['adv.cu'] = swap('adv.cu', 'count_characters', 'collect', 'largest')
quarter = get('if (t < 64)'); half = get('(t + 128) % 256'); SMALL = r'''#include "%s/../../../src/world/kit.h"
#include <cstring>
const int N = 1 << 20;
__global__ void half_block(const float* loss, float* out) { __shared__ float s[256]; int t = threadIdx.x, i = blockIdx.x * 256 + t;
%s
}
__global__ void quarter(const float* loss, float* out) { __shared__ float s[256]; int t = threadIdx.x, i = blockIdx.x * 256 + t;
%s
}
__global__ void fourth(const float* loss, float* out) { __shared__ float s[256]; int t = threadIdx.x, i = blockIdx.x * 256 + t; s[t] = loss[i];
%s
}
%s
int main(int c, char** v) { std::vector<float> l(N); for (int i = 0; i < N; i++) l[i] = i * 7 %% 23 * 0.25f; float *x = to_card(l), *o = on_card<float>(N); int bad = 0;
  if (!strcmp(v[1], "half")) half_block<<<4096, 256>>>(x, o); int q = !strcmp(v[1], "quarter"), f = !strcmp(v[1], "fourth"); if (q) quarter<<<4096, 256>>>(x, o); if (f) fourth<<<4096, 256>>>(x, o); if (!strcmp(v[1], "shared")) first<<<4096, 256>>>(x, o);
  LAUNCHED(); CHECK(cudaDeviceSynchronize()); auto r = to_host(o, N); for (int i = 0; i < N; i++) if (q ? i %% 256 < 64 : f ? i %% 4 == 0 : 1) bad += r[i] != (q ? l[i] + l[i + 64] : f ? l[i] + l[i + 1] : (!strcmp(v[1], "half") ? l[i] + l[i ^ 128] : !strcmp(v[1], "shared") ? l[i] : 1)); printf("ended, wrong %%d\n", bad); }
''' % (here, code(half), code(quarter), word('if (t % 4 == 0) { __syncthreads(); out[i] = s[t] + s[t + 1]; }'), '__global__ void first(const float* loss, float* out) {\n' + [x for x in L if x.startswith('__shared__ float s[256];')][0] + '\n__syncthreads(); out[i] = s[t]; }')
progs['small'] = SMALL
runs = {'hang.cu': ['arms 1', 'cured 4096', 'chain 1020', 'chain 1021'], 'probe.cu': ['4'], 'adv.cu': [''], 'small': ['half', *['quarter'] * 5, *['fourth'] * 5, 'shared']}; sh = []
for k, (name, s) in enumerate(progs.items()):
    open(f'{B}/l{k}.cu', 'w').write(s); q = subprocess.run(['nvcc'] + (['-O3', '-std=c++17'] if name in runs and name != 'hang.cu' and name != 'probe.cu' else []) + ['-arch=sm_120', f'{B}/l{k}.cu', '-o', f'{B}/l{k}'], capture_output=True, text=True)
    if q.returncode: print('DOES NOT BUILD', name, q.stderr); sys.exit(1)
    for a in runs.get(name, [''] * (3 if 'behind' in name else 5)): sh.append(f'echo "== {name} {a}"; timeout {20 if name in ("adv.cu", "probe.cu") else 4} {B}/l{k} {a} | head -12; echo "exit ${{PIPESTATUS[0]}}"')
t = [x for x in L if 'index_add_' in x][0]; open(f'{B}/l_index.py', 'w').write(t); sh.append(f'echo "== torch listing"; python {B}/l_index.py'); open(f'{B}/l.sh', 'w').write('\n'.join(sh)); print(len(L), 'listings on the page,', len(progs), 'programs built')
