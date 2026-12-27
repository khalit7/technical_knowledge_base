// Lesson 6: how fast could it be? The card's limits, measured, and the square kernel against them. "Bytes" are those of the arrays, not what a counter saw.
#include "../kit.h"

__global__ void square(const float* x, float* y, int n) { int i = blockIdx.x * blockDim.x + threadIdx.x; if (i < n) y[i] = x[i] * x[i]; }
// every thread adds up `reads` numbers, each 256 places after the last; nothing is written: the comparison only keeps the compiler from dropping the reads
__global__ void read_only(const float* x, float* never, int n, int reads) {
  int i = blockIdx.x * reads * 256 + threadIdx.x; float s = 0;      // n is a power of two: & (n - 1) starts again at 0 after the last number
  for (int k = 0; k < reads; k++) s += x[(i + k * 256) & (n - 1)];
  if (s == 12345.678f) *never = s;
}
// 8 independent chains of multiply-and-add: no memory at all
__global__ void only_calculate(float* never, float a, float b, int rounds) {
  float v[8]; for (int k = 0; k < 8; k++) v[k] = threadIdx.x + k;
  #pragma unroll 16                                                // fewer jumps back per calculation: a jump also takes a turn
  for (int r = 0; r < rounds; r++) for (int k = 0; k < 8; k++) v[k] = v[k] * a + b;
  float s = 0; for (float w : v) s += w; if (s == 12345.678f) *never = s;
}
// rounds: multiply-and-adds; two calculations per number read: from "bytes bind" to "calculations bind"
__global__ void more_work(const float* x, float* y, int n, float a, float b, int rounds) {
  int i = blockIdx.x * blockDim.x + threadIdx.x; float v = x[i];
  #pragma unroll 64
  for (int r = 0; r < rounds; r++) v = v * a + b;
  y[i] = v;
}

void step(int rounds, const float* x, float* y, int n) {
  char name[64]; snprintf(name, 64, "%d calculations per number", 2 * rounds);
  report(name, card_ms([&] { more_work<<<n / 256, 256>>>(x, y, n, 0.99f, 0.01f, rounds); }), 8.0 * n, 2.0 * rounds * n);
}

int main() {
  const int n = 1 << 28; float *x = on_card<float>(n), *y = on_card<float>(n);   // 268,435,456 numbers, 1,073,741,824 bytes each
  CHECK(cudaMemset(x, 0, 4L * n));
  double ms = card_ms([&] { read_only<<<n / 256 / 64, 256>>>(x, y, n, 64); });
  printf("limit | reading 1,073,741,824 bytes from device memory | %.1f µs | %.0f GB per second\n", ms * 1e3, 4.0 * n / ms / 1e6);
  const int m = 1 << 24;                                                          // 67,108,864 bytes: fits into the L2 cache
  ms = card_ms([&] { read_only<<<32 * (m / 256 / 64), 256>>>(x, y, m, 64); });
  printf("limit | reading 67,108,864 bytes that are in the L2 cache, 32 times | %.1f µs | %.0f GB per second\n", ms * 1e3, 32 * 4.0 * m / ms / 1e6);
  ms = card_ms([&] { only_calculate<<<170 * 64, 256>>>(y, 0.99f, 0.01f, 4096); });
  printf("limit | %.0f calculations and no memory | %.1f µs | %.1f thousand billion per second\n", 170.0 * 64 * 256 * 4096 * 16, ms * 1e3, 170.0 * 64 * 256 * 4096 * 16 / ms / 1e9);
  report("square, 1 calculation per 8 bytes", card_ms([&] { square<<<n / 256, 256>>>(x, y, n); }), 8.0 * n, n);
  for (int rounds : {8, 64, 256, 512, 1024}) step(rounds, x, y, n);
}
