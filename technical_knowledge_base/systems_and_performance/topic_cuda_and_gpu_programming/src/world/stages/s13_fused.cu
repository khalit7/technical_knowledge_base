// Lesson 13: scale, mask and softmax of the attention scores, as three kernels that hand their numbers over in device memory, and as one.
// counters: dram__bytes_op_read.sum,dram__bytes_op_write.sum
#include "../kit.h"
#include "rows.h"

__global__ void scale(const float* x, float* y, size_t n, float f) { size_t i = (size_t)blockIdx.x * blockDim.x + threadIdx.x; if (i < n) y[i] = x[i] * f; }
constexpr int T = 64;                                                     // characters in a window: rows and columns of one table
// a character may not look at later ones: in row r of a window the places after r get minus infinity
__global__ void mask(const float* x, float* y, size_t n) { size_t i = (size_t)blockIdx.x * blockDim.x + threadIdx.x; if (i < n) { int col = i % T, row = i / T % T; y[i] = col > row ? -INFINITY : x[i]; } }
__global__ void softmax(const float* x, float* y, int rows) {
  const int lane = threadIdx.x % 32, row = blockIdx.x * (blockDim.x / 32) + threadIdx.x / 32; if (row >= rows) return;
  x += (size_t)row * T + lane; y += (size_t)row * T + lane;
  float v[T / 32], m = -INFINITY, s = 0;
  for (int k = 0; k < T / 32; k++) { v[k] = x[32 * k]; m = fmaxf(m, v[k]); }
  m = warp_max(m);
  for (int k = 0; k < T / 32; k++) { v[k] = expf(v[k] - m); s += v[k]; }
  s = 1 / warp_sum(s);
  for (int k = 0; k < T / 32; k++) y[32 * k] = v[k] * s;
}
// the same with the work of the other two in its first loop: the number never leaves its register
__global__ void fused(const float* x, float* y, int rows, float f) {
  const int lane = threadIdx.x % 32, row = blockIdx.x * (blockDim.x / 32) + threadIdx.x / 32; if (row >= rows) return;
  x += (size_t)row * T + lane; y += (size_t)row * T + lane;
  float v[T / 32], m = -INFINITY, s = 0;
  for (int k = 0; k < T / 32; k++) { v[k] = lane + 32 * k > row % T ? -INFINITY : x[32 * k] * f; m = fmaxf(m, v[k]); }
  m = warp_max(m);
  for (int k = 0; k < T / 32; k++) { v[k] = expf(v[k] - m); s += v[k]; }
  s = 1 / warp_sum(s);
  for (int k = 0; k < T / 32; k++) y[32 * k] = v[k] * s;
}

int main() {
  const float f = 1 / sqrtf(64);                         // 64 numbers per head: divide by 8
  for (int big : {0, 1}) {
    const int rows = big ? 1 << 21 : 2048; const size_t n = (size_t)rows * T; auto h = numbers(n, 3, -20, 20);
    float *x = to_card(h), *a = on_card<float>(n), *b = on_card<float>(n), *y = on_card<float>(n); std::vector<double> w(n);
    for (size_t r = 0; r < (size_t)rows; r++) { int last = r % T; double m = -1e9, s = 0; for (int c = 0; c <= last; c++) m = std::max(m, h[r * T + c] / 8.0); for (int c = 0; c <= last; c++) s += std::exp(h[r * T + c] / 8.0 - m); for (int c = 0; c <= last; c++) w[r * T + c] = std::exp(h[r * T + c] / 8.0 - m) / s; }
    auto three = [&] { scale<<<n / 256, 256>>>(x, a, n, f); mask<<<n / 256, 256>>>(a, b, n); softmax<<<rows / 8, 256>>>(b, y, rows); };
    auto one = [&] { fused<<<rows / 8, 256>>>(x, y, rows, f); };
    snprintf(SIZE, 64, ", %d rows", rows);
    three(); LAUNCHED(); answer("three kernels", largest_difference(to_host(y, n), w), "a loop in 64 bit");
    one(); LAUNCHED(); answer("one kernel", largest_difference(to_host(y, n), w), "a loop in 64 bit");
    report("three kernels", card_ms(three), 8.0 * n, 6.0 * n);
    // the compiler reads a score only where it is not hidden, in pieces of 32 bytes: (8 + 16 + ... + 64) of 8 x 64 = 9/16. So 4 x 9/16 + 4 = 6.25 bytes per number
    report("one kernel", card_ms(one), 6.25 * n, 6.0 * n);
    cudaFree(x); cudaFree(a); cudaFree(b); cudaFree(y);
  }
}
