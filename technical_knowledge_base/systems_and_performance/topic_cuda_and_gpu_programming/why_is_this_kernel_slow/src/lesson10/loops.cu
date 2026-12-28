// Lesson 10, section 8: the same loop with its number of steps as an argument and fixed in the code; and how long the processor sorts C's numbers.
// loops: times; loops once: one launch each, for the profiler; loops clock: the clock and the power while each runs
#include "three_kernels.h"
#include <chrono>
#include <cstring>
__global__ void given(const float* x, float* y, int stride, int steps) {      // read_and_work of cases.cu
  int i = blockIdx.x * blockDim.x + threadIdx.x; float v = x[(size_t)i * stride];
  for (int k = 0; k < steps; k++) v = v * 0.99f + 0.01f;
  y[i] = v;
}
template <int steps> __global__ void fixed_steps(const float* x, float* y) {
  int i = blockIdx.x * blockDim.x + threadIdx.x; float v = x[i];
  for (int k = 0; k < steps; k++) v = v * 0.99f + 0.01f;
  y[i] = v;
}
int main(int words, char** word) {
  bool once = words > 1 && !strcmp(word[1], "once"), clock = words > 1 && !strcmp(word[1], "clock"); float *h = new float[n], *x, *y;
  using T = std::chrono::steady_clock;
  if (words == 1) {
    for (int i = 0; i < n; i++) h[i] = i % 32 == 7 ? 33.5f : 1.08f;
    auto a = T::now(); std::sort(h, h + n); printf("sort | %.0f\n", std::chrono::duration<double, std::milli>(T::now() - a).count());
  }
  for (int i = 0; i < n; i++) h[i] = i % 1000 * 0.002f - 1;
  CHECK(cudaMalloc(&x, n * 4L)); CHECK(cudaMalloc(&y, n * 4L)); CHECK(cudaMemcpy(x, h, n * 4L, cudaMemcpyHostToDevice));
  const char* name[4] = {"1024 given", "1024 fixed", "4096 given", "4096 fixed"};
  cudaEvent_t a, b; CHECK(cudaEventCreate(&a)); CHECK(cudaEventCreate(&b));
  for (int w = 0; w < 4; w++) {
    auto go = [&] {
      if (w == 0) given<<<n / 512, 512>>>(x, y, 1, 1024);
      if (w == 1) fixed_steps<1024><<<n / 512, 512>>>(x, y);
      if (w == 2) given<<<n / 512, 512>>>(x, y, 1, 4096);
      if (w == 3) fixed_steps<4096><<<n / 512, 512>>>(x, y);
    };
    if (clock) {
      auto t0 = T::now(); while (T::now() - t0 < std::chrono::milliseconds(3000)) { for (int r = 0; r < 20; r++) go(); CHECK(cudaDeviceSynchronize()); }
      for (int r = 0; r < 400; r++) go();
      printf("%s | ", name[w]); fflush(stdout);
      if (system("nvidia-smi -i 0 --query-gpu=clocks.sm,power.draw --format=csv,noheader")) return 1;
      CHECK(cudaDeviceSynchronize()); continue;
    }
    float t[121];
    for (int r = 0; r < (once ? 1 : 121); r++) { CHECK(cudaEventRecord(a)); go(); CHECK(cudaGetLastError()); CHECK(cudaEventRecord(b)); CHECK(cudaEventSynchronize(b)); CHECK(cudaEventElapsedTime(&t[r], a, b)); }
    if (!once) { std::sort(t + 100, t + 121); printf("%s | %.0f\n", name[w], t[110] * 1000); }
  }
}
