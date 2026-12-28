// Lesson 11, the combined problem of part 2: one kernel, repaired step by step. A line: name | µs | largest difference from the processor. `KIT_ONCE=1`: one launch each, for the counters
#include "../../../src/world/kit.h"
__global__ void half_sum(const float* x, float* y, int cols) {
  int r = blockIdx.x * blockDim.x + threadIdx.x;
  y[r] = 0;
  for (int c = 0; c < cols; c++) y[r] += 0.5 * x[r * cols + c];
}
__global__ void with_f(const float* x, float* y, int cols) {
  int r = blockIdx.x * blockDim.x + threadIdx.x;
  y[r] = 0;
  for (int c = 0; c < cols; c++) y[r] += 0.5f * x[r * cols + c];
}
__global__ void with_s(const float* x, float* y, int cols) {
  int r = blockIdx.x * blockDim.x + threadIdx.x;
  float s = 0;
  for (int c = 0; c < cols; c++) s += 0.5 * x[r * cols + c];
  y[r] = s;
}
__global__ void with_f_and_s(const float* x, float* y, int cols) {
  int r = blockIdx.x * blockDim.x + threadIdx.x;
  float s = 0;
  for (int c = 0; c < cols; c++) s += 0.5f * x[r * cols + c];
  y[r] = s;
}
int main() {
  const int rows = 2097152, cols = 64, n = rows * cols;
  std::vector<float> x(n); for (int i = 0; i < n; i++) x[i] = i % 7 + 1;
  std::vector<float> want(rows, 0); for (int i = 0; i < n; i++) want[i / cols] += 0.5f * x[i];
  float *cx = to_card(x), *cy = on_card<float>(rows);
#define ROW(k, b) { CHECK(cudaMemset(cy, 255, rows * 4)); double t = card_ms([&] { k<<<rows / b, b>>>(cx, cy, cols); }); printf("%s, blocks of %d | %.1f | %g\n", #k, b, 1000 * t, largest_difference(to_host(cy, rows), want)); }
  ROW(half_sum, 32) ROW(half_sum, 256) ROW(with_f, 32) ROW(with_f, 256) ROW(with_s, 32) ROW(with_s, 256) ROW(with_f_and_s, 32) ROW(with_f_and_s, 256)
}
