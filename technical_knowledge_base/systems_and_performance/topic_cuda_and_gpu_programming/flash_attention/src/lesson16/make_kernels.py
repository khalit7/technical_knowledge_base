"""Writes the kernels that are only measured, from flash.cu's kernel (every change is made exactly once, or the script stops).
usage: python3 make_kernels.py <build folder>     -> kernels.cu, plain_<places>.cu, watch.cu"""
import os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); B = sys.argv[1]; src = open(H + '/flash.cu').read(); plain = open(H + '/plain.cu').read()
i, j = src.index('// Q, K, V, out: heads'), src.index('const int heads'); head, kernel = src[:i], src[i:j]
def change(s, *pairs):
    for a, b in pairs: assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
    return s
name = lambda n: ('void flash(', f'void {n}(')
more = [change(kernel, name('flash_all'), ('tile <= row', 'tile < places')),                                        # no tile is left out, the rule hides
        change(kernel, name('flash_table'), ('tile <= row', 'tile < places'), ('float* out, int places)', 'float* out, int places, const bool* table)'), ('key > query ?', '!table[query * places + key] ?')),   # the rule comes as a table
        change(kernel, name('flash_uncorrected'), ('expf(most[r] - now[r])', '1'))]                                 # WRONG on purpose
wide = open(H + '/flash_wide.cu').read(); wide = wide[wide.index('// 32 queries'):]; wname = lambda n: ('void flash_wide(', f'void {n}(')
# the order of the thread blocks: heads along x and the last queries first; and the mistake: the last queries first, but head after head
turn = lambda q: (f'int row = blockIdx.x * {q};', f'int row = places - {q} - blockIdx.y * {q};'); headx = ('int head = blockIdx.y', 'int head = blockIdx.x')
first = change(kernel, name('flash_long_first'), turn(64), headx) + change(wide, wname('flash_wide_long_first'), turn(128), headx) + change(wide, wname('flash_wide_head_after_head'), ('int row = blockIdx.x * 128;', 'int row = places - 128 - blockIdx.x * 128;'))
# tests of single causes. Two of them give wrong results on purpose: only their time counts
xk, xv = '        deal_rows(x, &k[n * 16 + lane % 16][part * 16 + lane / 16 * 8]);', '        deal_columns(y, &v[n * 16 + lane % 16][c * 16 + lane / 16 * 8]);'
tests = change(kernel, name('test_quarter_dealt'), (xk, '        if (part == 0) deal_rows(xs[n], &k[n * 16 + lane % 16][lane / 16 * 8]);\n        for (int z = 0; z < 4; z++) x[z] = xs[n][z];'), ('    float s[8][4] = {}; ', '    unsigned xs[4][4];\n    float s[8][4] = {}; '),
               (xv, '        if (c == 0) deal_columns(ys, &v[n * 16 + lane % 16][lane / 16 * 8]);\n        for (int z = 0; z < 4; z++) y[z] = ys[z];'), ('      #pragma unroll\n      for (int c = 0; c < 4; c++) {', '      unsigned ys[4];\n      #pragma unroll\n      for (int c = 0; c < 4; c++) {'))
tests += change(kernel, name('test_no_exp'), ('s[n][i] = expf(s[n][i] - most[i / 2]);', 's[n][i] = 1.0f + 0.1f * (s[n][i] - most[i / 2]);'), ('key > query ? -INFINITY :', 'key > query ? -9.0f :'))
w64 = change(wide, wname('test_64_threads'), ('q[128][64]', 'q[64][64]'), ('blockIdx.x * 128;', 'blockIdx.x * 64;'), ('tile < row + 128', 'tile <= row')); tests += w64.replace('j * 1024', 'j * 512').replace('j < 4; j++) {\n      int at = me', 'j < 8; j++) {\n      int at = me').replace('got_k[4], got_v[4]', 'got_k[8], got_v[8]')
b256 = change(kernel, name('test_256_threads'), ('q[64][64]', 'q[128][64]'), ('blockIdx.x * 64;', 'blockIdx.x * 128;'), ('tile <= row', 'tile < row + 128'), ('got_k[4], got_v[4]', 'got_k[2], got_v[2]')); at = b256.index('got_k[2]'); tests += (b256[:at] + b256[at:].replace('j < 4; j++)', 'j < 2; j++)')).replace('j * 1024', 'j * 2048')
lib = '''
extern "C" int go(int what, const bf16* Q, const bf16* K, const bf16* V, float* out, int heads, int places, const bool* table, cudaStream_t s) {
  dim3 G(places / 64, heads), W(places / 128, heads), GX(heads, places / 64), WX(heads, places / 128);
  switch (what) {
    case 0: flash<<<G, 128, 0, s>>>(Q, K, V, out, places); break;
    case 1: flash_all<<<G, 128, 0, s>>>(Q, K, V, out, places); break;
    case 2: flash_table<<<G, 128, 0, s>>>(Q, K, V, out, places, table); break;
    case 3: flash_uncorrected<<<G, 128, 0, s>>>(Q, K, V, out, places); break;
    case 4: flash_long_first<<<GX, 128, 0, s>>>(Q, K, V, out, places); break;
    case 5: flash_wide<<<W, 128, 0, s>>>(Q, K, V, out, places); break;
    case 6: flash_wide_head_after_head<<<W, 128, 0, s>>>(Q, K, V, out, places); break;
    case 7: flash_wide_long_first<<<WX, 128, 0, s>>>(Q, K, V, out, places); break;
    case 8: test_quarter_dealt<<<G, 128, 0, s>>>(Q, K, V, out, places); break;
    case 9: test_no_exp<<<G, 128, 0, s>>>(Q, K, V, out, places); break;
    case 10: test_64_threads<<<G, 64, 0, s>>>(Q, K, V, out, places); break;
    case 11: test_256_threads<<<W, 256, 0, s>>>(Q, K, V, out, places);
  }
  return cudaGetLastError();
}
'''
open(B + '/kernels.cu', 'w').write(head + kernel + ''.join(more) + wide + first + tests + lib)
# plain for other lengths, called from Python
for places in (64, 1024, 4096):
    s = change(plain[:plain.index('// time between two marks')], ('places = 4096', f'places = {places}'))
    s += '''
extern "C" int go(int what, const bf16* Q, const bf16* K, const bf16* V, float* t, bf16* u, float* out, cudaStream_t s) {
  if (!handle) BLAS(cublasCreate(&handle)); BLAS(cublasSetStream(handle, s));
  cards[0] = (bf16*)Q; cards[1] = (bf16*)K; cards[2] = (bf16*)V; scores = t; shares = u; card_out = out;
  if (what & 1) make_scores();
  if (what & 2) hide<<<rows, 256, 0, s>>>(scores);
  if (what & 4) softmax<<<rows / 4, 128, 0, s>>>(scores, shares);
  if (what & 8) mix_values();
  return cudaGetLastError();
}
'''
    open(f'{B}/plain_{places}.cu', 'w').write(s)
# one lane tells what it holds in the first turns
watch = change(src, ('    #pragma unroll\n    for (int n = 0; n < 4; n++) {                       // 6.', '''    if (blockIdx.x == 2 && blockIdx.y == 13 && me == 5)
      printf("turn %d | keys %d and %d: weights %.4f %.4f | largest %.4f | factor %.4f | sum %.4f\\n", tile / 64, tile + p, tile + p + 1, s[0][0], s[0][1], most[0], watched, sum[0]);
    #pragma unroll
    for (int n = 0; n < 4; n++) {                       // 6.'''), ('      sum[r] *= factor;', '      sum[r] *= factor; if (r == 0) watched = factor;'), ('    float now[2] = {most[0], most[1]};', '    float watched = 0, now[2] = {most[0], most[1]};'), ('k < 41', 'k < 1'), ('ms[30]', 'ms[0]'), ('  std::sort(ms + 20, ms + 41);\n', ''))
open(B + '/watch.cu', 'w').write(watch)
