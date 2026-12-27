// Lesson 12: softmax and LayerNorm over rows. First one thread per row, which reads a whole row alone; then one warp per row, which halves with its neighbours.
// counters: dram__bytes_op_read.sum,dram__bytes_op_write.sum,l1tex__average_t_sectors_per_request_pipe_lsu_mem_global_op_ld.ratio
#include "../kit.h"
#include "rows.h"

__global__ void softmax_thread(const float* x, float* y, int rows, int cols) {
  int row = blockIdx.x * blockDim.x + threadIdx.x; if (row >= rows) return;
  x += (size_t)row * cols; y += (size_t)row * cols;
  float m = -INFINITY, s = 0;
  for (int c = 0; c < cols; c++) m = fmaxf(m, x[c]);           // the largest score: subtracting it keeps exp from overflowing
  for (int c = 0; c < cols; c++) s += expf(x[c] - m);
  for (int c = 0; c < cols; c++) y[c] = expf(x[c] - m) / s;
}
constexpr int S = 64, L = 256;                                // numbers per row: softmax, LayerNorm
__global__ void softmax_warp(const float* x, float* y, int rows) {
  const int lane = threadIdx.x % 32, row = blockIdx.x * (blockDim.x / 32) + threadIdx.x / 32, mine = S / 32; if (row >= rows) return;
  x += (size_t)row * S + lane; y += (size_t)row * S + lane;
  float v[mine], m = -INFINITY, s = 0;                          // my numbers stay in registers: the row is read once
  for (int k = 0; k < mine; k++) { v[k] = x[32 * k]; m = fmaxf(m, v[k]); }
  m = warp_max(m);
  for (int k = 0; k < mine; k++) { v[k] = expf(v[k] - m); s += v[k]; }
  s = 1 / warp_sum(s);
  for (int k = 0; k < mine; k++) y[32 * k] = v[k] * s;
}
__global__ void layernorm_thread(const float* x, const float* scale, const float* shift, float* y, int rows, int cols) {
  int row = blockIdx.x * blockDim.x + threadIdx.x; if (row >= rows) return;
  x += (size_t)row * cols; y += (size_t)row * cols;
  float mean = 0, var = 0;
  for (int c = 0; c < cols; c++) mean += x[c] / cols;
  for (int c = 0; c < cols; c++) var += (x[c] - mean) * (x[c] - mean) / cols;
  for (int c = 0; c < cols; c++) y[c] = (x[c] - mean) / sqrtf(var + 1e-5f) * scale[c] + shift[c];
}
__global__ void layernorm_warp(const float* x, const float* scale, const float* shift, float* y, int rows) {
  const int lane = threadIdx.x % 32, row = blockIdx.x * (blockDim.x / 32) + threadIdx.x / 32, mine = L / 32; if (row >= rows) return;
  x += (size_t)row * L + lane; y += (size_t)row * L + lane;
  float v[mine], mean = 0, var = 0;
  for (int k = 0; k < mine; k++) mean += v[k] = x[32 * k];
  mean = warp_sum(mean) / L;
  for (int k = 0; k < mine; k++) { v[k] -= mean; var += v[k] * v[k]; }
  float f = 1 / sqrtf(warp_sum(var) / L + 1e-5f);
  for (int k = 0; k < mine; k++) y[32 * k] = v[k] * f * scale[lane + 32 * k] + shift[lane + 32 * k];
}

int main() {
  // the GPT: softmax over 8 windows x 4 heads x 64 characters = 2,048 rows of 64; LayerNorm over 512 rows of 256. Then 1,024 times as many rows: too much for the L2 cache
  for (int big : {0, 1}) {
    const int rows = big ? 1 << 21 : 2048, cols = 64; const size_t n = (size_t)rows * cols; auto h = numbers(n, 3, -5, 5);
    float *x = to_card(h), *y = on_card<float>(n); std::vector<double> w(n);
    for (int r = 0; r < rows; r++) { double m = -1e9, s = 0; for (int c = 0; c < cols; c++) m = std::max(m, (double)h[(size_t)r * cols + c]); for (int c = 0; c < cols; c++) s += std::exp(h[(size_t)r * cols + c] - m); for (int c = 0; c < cols; c++) w[(size_t)r * cols + c] = std::exp(h[(size_t)r * cols + c] - m) / s; }
    auto a = [&] { softmax_thread<<<(rows + 255) / 256, 256>>>(x, y, rows, cols); }; auto b = [&] { softmax_warp<<<rows / 8, 256>>>(x, y, rows); };
    snprintf(SIZE, 64, ", %d rows", rows);
    a(); LAUNCHED(); answer("softmax, one thread per row", largest_difference(to_host(y, n), w), "a loop in 64 bit");
    b(); LAUNCHED(); answer("softmax, one warp per row", largest_difference(to_host(y, n), w), "a loop in 64 bit");
    report("softmax, one thread per row", card_ms(a), 8.0 * n, 4.0 * n); report("softmax, one warp per row", card_ms(b), 8.0 * n, 4.0 * n);
    cudaFree(x); cudaFree(y);
  }
  for (int big : {0, 1}) {
    const int rows = big ? 1 << 19 : 512, cols = 256; const size_t n = (size_t)rows * cols; auto h = numbers(n, 4, -2, 3), hs = numbers(cols, 5, 0.5, 1.5), hb = numbers(cols, 6);
    float *x = to_card(h), *y = on_card<float>(n), *s = to_card(hs), *t = to_card(hb); std::vector<double> w(n);
    for (int r = 0; r < rows; r++) { const float* q = &h[(size_t)r * cols]; double m = 0, v = 0; for (int c = 0; c < cols; c++) m += q[c] / (double)cols; for (int c = 0; c < cols; c++) v += (q[c] - m) * (q[c] - m) / cols; for (int c = 0; c < cols; c++) w[(size_t)r * cols + c] = (q[c] - m) / std::sqrt(v + 1e-5) * hs[c] + hb[c]; }
    auto a = [&] { layernorm_thread<<<(rows + 255) / 256, 256>>>(x, s, t, y, rows, cols); }; auto b = [&] { layernorm_warp<<<rows / 8, 256>>>(x, s, t, y, rows); };
    snprintf(SIZE, 64, ", %d rows", rows);
    a(); LAUNCHED(); answer("LayerNorm, one thread per row", largest_difference(to_host(y, n), w), "a loop in 64 bit");
    b(); LAUNCHED(); answer("LayerNorm, one warp per row", largest_difference(to_host(y, n), w), "a loop in 64 bit");
    report("LayerNorm, one thread per row", card_ms(a), 8.0 * n, 7.0 * n); report("LayerNorm, one warp per row", card_ms(b), 8.0 * n, 7.0 * n);
    cudaFree(x); cudaFree(y);
  }
}
