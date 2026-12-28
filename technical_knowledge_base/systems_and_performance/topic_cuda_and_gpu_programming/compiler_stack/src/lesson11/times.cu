// Lesson 11: times of single kernels, by events on the card (kit.h of the course's world): middle of 21 launches. A line: name | µs | largest difference from the processor
// `./times once` launches each kernel once, for the counters
#include "../../../src/world/kit.h"
__global__ void row_sum(const float* x, float* y, int cols) {
  int r = blockIdx.x * blockDim.x + threadIdx.x;
  y[r] = 0;
  for (int c = 0; c < cols; c++) y[r] += x[r * cols + c];
}
__global__ void row_sum_promise(const float* __restrict__ x, float* __restrict__ y, int cols) {
  int r = blockIdx.x * blockDim.x + threadIdx.x;
  y[r] = 0;
  for (int c = 0; c < cols; c++) y[r] += x[r * cols + c];
}
__global__ void row_sum_own(const float* x, float* y, int cols) {
  int r = blockIdx.x * blockDim.x + threadIdx.x;
  float s = 0;
  for (int c = 0; c < cols; c++) s += x[r * cols + c];
  y[r] = s;
}
__global__ void many_divisions(const float* x, float* y, int n, int steps) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) { float v = x[i]; for (int k = 0; k < steps; k++) v = 1 / v + 0.5f; y[i] = v; }
}
int main() {
  const int rows = 2097152, cols = 64, n = rows * cols;
  std::vector<float> x(n); for (int i = 0; i < n; i++) x[i] = i % 7 + 1;       // whole numbers: every order of adding is exact
  std::vector<float> want(rows, 0); for (int i = 0; i < n; i++) want[i / cols] += x[i];
  float *cx = to_card(x), *cy = on_card<float>(n);
#define ROW(k) { CHECK(cudaMemset(cy, 255, rows * 4)); double t = card_ms([&] { k<<<rows / 256, 256>>>(cx, cy, cols); }); printf("%s | %.1f | %g\n", #k, 1000 * t, largest_difference(to_host(cy, rows), want)); }
  ROW(row_sum) ROW(row_sum_promise) ROW(row_sum_own)
  const int m = n / 2; std::vector<float> d(7); for (int i = 0; i < 7; i++) { float v = i + 1; for (int k = 0; k < 256; k++) v = 1 / v + 0.5f; d[i] = v; }
  double t = card_ms([&] { many_divisions<<<m / 256, 256>>>(cx, cy, m, 256); }); printf("many_divisions | %.1f | %g\n", 1000 * t, largest_difference(to_host(cy, 7), d));
}
