// What does starting alone cost? A kernel that does nothing, beside the squares; and the loop for ten numbers, averaged over a million calls (one call is shorter than one look at the clock).
#include "../world/kit.h"
__global__ void nothing() {}
__global__ void square(const float* x, float* y, int n) { int i = blockIdx.x * blockDim.x + threadIdx.x; if (i < n) y[i] = x[i] * x[i]; }
__attribute__((noinline)) void loop(const float* x, float* y, int n) { for (int i = 0; i < n; i++) y[i] = x[i] * x[i]; }
int main() {
  for (int n : {10, 100000, 1000000}) {
    float *cx = to_card(numbers(n)), *cy = on_card<float>(n); int b = (n + 255) / 256;
    double e = card_ms([&] { nothing<<<b, 256>>>(); }, 201), s = card_ms([&] { square<<<b, 256>>>(cx, cy, n); }, 201);
    printf("%7d numbers, %4d thread blocks of 256 | a kernel that does nothing %.2f us | the squares %.2f us\n", n, b, e * 1e3, s * 1e3);
  }
  for (int b : {10, 391, 2000, 3907, 8000}) printf("a kernel that does nothing, %4d thread blocks of 256: %.2f us\n", b, card_ms([&] { nothing<<<b, 256>>>(); }, 201) * 1e3);
  // the stopwatch at the processor: from the launch until the card has finished, with and without a copy of the numbers just before it
  { const int n = 1000000, b = 3907; std::vector<float> h = numbers(n); float *cx = to_card(h), *cy = on_card<float>(n);
    auto timed = [&](bool copy, bool work) { std::vector<double> t; for (int r = 0; r < 201; r++) {
        if (copy) CHECK(cudaMemcpy(cx, h.data(), 4 * n, cudaMemcpyHostToDevice)); CHECK(cudaDeviceSynchronize());
        auto a = std::chrono::steady_clock::now(); if (work) square<<<b, 256>>>(cx, cy, n); else nothing<<<b, 256>>>(); CHECK(cudaDeviceSynchronize());
        t.push_back(std::chrono::duration<double, std::micro>(std::chrono::steady_clock::now() - a).count()); } LAUNCHED(); return median(t); };
    for (bool work : {true, false}) printf("stopwatch at the processor, 3907 thread blocks, %s | no copy just before %.1f us | right after a copy %.1f us\n", work ? "the squares" : "a kernel that does nothing", timed(false, work), timed(true, work)); }
  std::vector<float> x = numbers(10), y(10); const int calls = 1000000;
  double t = host_ms([&] { for (int c = 0; c < calls; c++) { loop(x.data(), y.data(), 10); asm volatile("" ::: "memory"); } }, 21);
  printf("the loop on the processor for ten numbers, one of %d calls: %.5f us\n", calls, t * 1e3 / calls);
}
