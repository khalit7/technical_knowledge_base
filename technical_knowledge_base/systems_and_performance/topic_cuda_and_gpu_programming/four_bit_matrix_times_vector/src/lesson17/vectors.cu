// lesson 17, section 7: 1 to 64 vectors at once. "simple": 4 bits, one row for each warp; "R rows": the kernel of several.cu, x read once for R rows; "32 bits": one row for each warp.
// Vector v lies at x + v * cols; result v of a row at y[row * V + v]. Every kernel is checked on 1,000 rows against a 64-bit loop with the same weights.
#include "bench.h"
#define EACH(i, n) _Pragma("unroll") for (int i = 0; i < n; i++)
template <int V, int R> __global__ void four(const unsigned* codes, const float* scale, const float4* x, float* y, int rows, int cols) {
  int lane = threadIdx.x % 32, first = (blockIdx.x * (blockDim.x / 32) + threadIdx.x / 32) * R; if (first >= rows) return; const int words = cols / 8;
  float sum[R][V]; EACH(r, R) EACH(v, V) sum[r][v] = 0;
  for (int i = lane; i < words; i += 32) {
    float w[R][8]; EACH(r, R) { int place = (first + r) * words + i; unsigned word = codes[place]; float s = scale[place / 4]; EACH(k, 8) w[r][k] = weight(word, k) * s; }
    EACH(v, V) { float4 a = x[v * (cols / 4) + i * 2], b = x[v * (cols / 4) + i * 2 + 1]; EACH(r, R) sum[r][v] += w[r][0] * a.x + w[r][1] * a.y + w[r][2] * a.z + w[r][3] * a.w + w[r][4] * b.x + w[r][5] * b.y + w[r][6] * b.z + w[r][7] * b.w; }
  }
  EACH(r, R) EACH(v, V) { float t = warp_sum(sum[r][v]); if (lane == 0) y[(first + r) * V + v] = t; }
}
template <int V> __global__ void full(const float* W, const float* x, float* y, int rows, int cols) {
  int lane = threadIdx.x % 32, row = blockIdx.x * (blockDim.x / 32) + threadIdx.x / 32; if (row >= rows) return; float sum[V]; EACH(v, V) sum[v] = 0;
  for (int c = lane; c < cols; c += 32) { float w = W[row * cols + c]; EACH(v, V) sum[v] += w * x[c + v * cols]; }
  EACH(v, V) { float t = warp_sum(sum[v]); if (lane == 0) y[row * V + v] = t; }
}
float *gW, *gx, *gy, *gs; unsigned* gc; std::vector<double> want[2], size_[2]; const int SEEN = 1000, MOST = 64; int row_of(int t) { return (t * 262LL + t / 7) % rows; }
void reference() {   // want[kind][t * MOST + v]: the 1,000 rows, kind 0: 4 bits, 1: 32 bits
  std::vector<float> x(cols * MOST), w(cols), s(cols / 32); std::vector<unsigned> c(cols / 8); CHECK(cudaMemcpy(x.data(), gx, x.size() * 4, cudaMemcpyDeviceToHost));
  for (int k = 0; k < 2; k++) want[k].assign(SEEN * MOST, 0), size_[k].assign(SEEN * MOST, 0);
  for (int t = 0; t < SEEN; t++) { size_t at = (size_t)row_of(t) * cols; CHECK(cudaMemcpy(w.data(), gW + at, cols * 4, cudaMemcpyDeviceToHost)); CHECK(cudaMemcpy(c.data(), gc + at / 8, cols / 2, cudaMemcpyDeviceToHost)); CHECK(cudaMemcpy(s.data(), gs + at / 32, cols / 8, cudaMemcpyDeviceToHost));
    for (int v = 0; v < MOST; v++) for (int i = 0; i < cols; i++) for (int k = 0; k < 2; k++) { double p = (k ? w[i] : ((int)(c[i / 8] >> 4 * (i % 8) & 15) - 8) * (double)s[i / 32]) * x[v * cols + i]; want[k][t * MOST + v] += p; size_[k][t * MOST + v] += fabs(p); } }
}
void run(int V, const char* name, int kind, const Launch& go) {
  if (counting()) { go(); CHECK(cudaGetLastError()); CHECK(cudaDeviceSynchronize()); return; }
  std::vector<float> y((size_t)rows * V); CHECK(cudaMemset(gy, 0xff, y.size() * 4)); go(); CHECK(cudaGetLastError()); CHECK(cudaMemcpy(y.data(), gy, y.size() * 4, cudaMemcpyDeviceToHost)); int wrong = 0;
  for (int t = 0; t < SEEN; t++) for (int v = 0; v < V; v++) wrong += !(fabs(y[(size_t)row_of(t) * V + v] - want[kind][t * MOST + v]) <= 1e-6 * size_[kind][t * MOST + v]);
  printf("%2d vectors | %-8s | %7.0f us | wrong %d of %d\n", V, name, events(go), wrong, SEEN * V); fflush(stdout);
}
template <int V, int R> void rowsof() { char n[20]; snprintf(n, 20, R == 1 ? "simple" : "%d rows", R); run(V, n, 0, [] { four<V, R><<<rows / R / 8, 256>>>(gc, gs, (float4*)gx, gy, rows, cols); }); }
template <int V> void all() {
  rowsof<V, 1>(); rowsof<V, 2>(); rowsof<V, 4>(); rowsof<V, 8>();
  if (V <= 32) run(V, "32 bits", 1, [] { full<V><<<rows / 8, 256>>>(gW, gx, gy, rows, cols); });
}
int main() {
  const size_t N = 1ull << 30; gW = on_card<float>(N); gx = on_card<float>(cols * MOST); gy = on_card<float>((size_t)rows * MOST); gs = on_card<float>(N / 32); gc = on_card<unsigned>(N / 8);
  fill_bits(gc, N / 8, 1); fill_floats(gx, cols * MOST, 2, 8); fill_floats(gs, N / 32, 3, .01f); fill_floats(gW, N, 4, 1); if (!counting()) reference();
  all<1>(); all<2>(); all<3>(); all<4>(); all<8>(); all<16>(); all<32>(); all<64>();
}
