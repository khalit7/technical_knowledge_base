// the same three steps on long rows: 16,384 rows of 8,192 scores (two windows of 8,192 characters), as many numbers as the lesson's large table. A warp takes a row.
#include "bench.h"
#ifndef C
#define C 8192
#endif
// the last visible character of a row; with 16,384 scores there are only 8,192 rows, so every second one of a window is taken: as many visible scores as in the other cases
#define STEP (C > 8192 ? 2 : 1)
#define ROW int lane = threadIdx.x % 32, row = blockIdx.x * (blockDim.x / 32) + threadIdx.x / 32, last = row * STEP % C; long long i = (long long)row * C + lane
__global__ void mask_long(const float* x, float* y, int n) { int i = blockIdx.x * blockDim.x + threadIdx.x; if (i >= n) return; int col = i % C, row = i / C; y[i] = col > row * STEP % C ? -INFINITY : x[i]; }
// reads the row twice, keeps two numbers for each lane
__global__ void softmax_long(const float* x, float* y) { ROW; (void)last; float m = -INFINITY, s = 0;
  for (int k = 0; k < C; k += 32) { float v = x[i + k], o = fmaxf(m, v); s = s * expf(m - o) + (v == -INFINITY ? 0 : expf(v - o)); m = o; }
  float M = warp_max(m); s = warp_sum(s * expf(m - M)); for (int k = 0; k < C; k += 32) y[i + k] = expf(x[i + k] - M) / s; }
#define SCORE(k) (lane + (k) > last ? -INFINITY : x[i + (k)] * f)
// joined, and every lane keeps its C / 32 numbers in registers
__global__ void joined_hold(const float* x, float* y, float f) {
  ROW;
  float v[C / 32], m = -INFINITY, s = 0;
#pragma unroll
  for (int k = 0; k < C / 32; k++) {
    v[k] = SCORE(32 * k);
    m = fmaxf(m, v[k]);
  }
  m = warp_max(m);
#pragma unroll
  for (int k = 0; k < C / 32; k++) {
    v[k] = expf(v[k] - m);
    s += v[k];
  }
  s = warp_sum(s);
#pragma unroll
  for (int k = 0; k < C / 32; k++) y[i + 32 * k] = v[k] / s;
}
// joined, three passes over the row of x: the largest, the sum, the shares
__global__ void joined_again(const float* x, float* y, float f) {
  ROW;
  float m = -INFINITY, s = 0;
  for (int k = 0; k < C; k += 32) m = fmaxf(m, SCORE(k));
  m = warp_max(m);
  for (int k = 0; k < C; k += 32) s += expf(SCORE(k) - m);
  s = warp_sum(s);
  for (int k = 0; k < C; k += 32) y[i + k] = expf(SCORE(k) - m) / s;
}
int main() {
  const int N = 134217728, R = N / C; std::vector<float> h(N), p(N), q(N); for (int i = 0; i < N; i++) h[i] = i * 7 % 23 - 11; float *x = card(N), *a = card(N), *b = card(N), *y = card(N); CHECK(cudaMemcpy(x, h.data(), N * 4L, cudaMemcpyHostToDevice));
  Launch three = [&] { scale<<<N / 256, 256>>>(x, a, N, f); mask_long<<<N / 256, 256>>>(a, b, N); softmax_long<<<R / 8, 256>>>(b, y); }, hold = [&] { joined_hold<<<R / 8, 256>>>(x, y, f); }, again = [&] { joined_again<<<R / 8, 256>>>(x, y, f); };
  auto off = [&](Launch go) { go(); CHECK(cudaGetLastError()); CHECK(cudaMemcpy(q.data(), y, N * 4L, cudaMemcpyDeviceToHost)); double d = 0; for (int r = 0; r < R; r += R / 64 - 1) { int last = r * STEP % C; double e = 0; std::vector<double> w(C); for (int c = 0; c <= last; c++) e += w[c] = exp(h[(size_t)r * C + c] / 8.0); for (int c = 0; c < C; c++) { double g = w[c] / e; d = std::max(d, fabs(q[(size_t)r * C + c] - g) / (g ? g : 1)); } } return d; };
  if (counting()) { three(); hold(); again(); CHECK(cudaDeviceSynchronize()); return 0; }
  printf("rows of %d | largest relative difference: three %.1e, hold %.1e, again %.1e\n", C, off(three), off(hold), off(again));
  printf("rows of %d | three %.0f | joined, kept in registers %.0f | joined, read again %.0f\n", C, events(three), events(hold), events(again)); return 0; }
