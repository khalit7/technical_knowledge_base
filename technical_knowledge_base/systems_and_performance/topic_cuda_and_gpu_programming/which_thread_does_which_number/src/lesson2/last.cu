// Section 3: 8 and 7 windows of the GPT's scores in thread blocks of 256, rounded down and up. The program without the if is not run here.
#include "../../../src/world/kit.h"
__global__ void add_bias(const float* x, const float* bias, float* y, int n, int cols) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) y[i] = x[i] + bias[i % cols];
}
int main() {
  const int cols = 43;
  for (int windows : {8, 7}) {
    int n = windows * 64 * cols; std::vector<float> x(n), b(cols), want(n);
    for (int i = 0; i < n; i++) x[i] = i; for (int c = 0; c < cols; c++) b[c] = 1000 * (c + 1);
    for (int i = 0; i < n; i++) want[i] = x[i] + b[i % cols];
    float *cx = to_card(x), *cb = to_card(b), *cy = on_card<float>(n);
    for (int blocks : {n / 256, (n + 255) / 256}) {
      CHECK(cudaMemset(cy, 0, n * 4)); add_bias<<<blocks, 256>>>(cx, cb, cy, n, cols); LAUNCHED();
      auto y = to_host(cy, n); int wrong = 0, first = -1; for (int i = 0; i < n; i++) if (y[i] != want[i]) { wrong++; if (first < 0) first = i; }
      printf("windows %d numbers %d blocks %d threads %d idle %d wrong %d first %d\n", windows, n, blocks, blocks * 256, std::max(0, blocks * 256 - n), wrong, first);
    }
  }
}
