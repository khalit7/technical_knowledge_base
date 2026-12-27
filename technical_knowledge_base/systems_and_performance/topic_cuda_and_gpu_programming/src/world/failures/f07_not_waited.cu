// Lesson 6: a stopwatch around the launch alone, and around the launch and the work.
#include "../kit.h"
__global__ void square(const float* x, float* y, int n) { int i = blockIdx.x * blockDim.x + threadIdx.x; if (i < n) y[i] = x[i] * x[i]; }
int main() {
  const int n = 1 << 28; float *x = on_card<float>(n), *y = on_card<float>(n); CHECK(cudaMemset(x, 0, 4L * n)); CHECK(cudaDeviceSynchronize());
  auto launch = [&] { square<<<n / 256, 256>>>(x, y, n); }; double right = card_ms(launch); std::vector<double> a, b;
  for (int r = 0; r < 21; r++) { a.push_back(host_ms(launch, 1)); CHECK(cudaDeviceSynchronize()); b.push_back(host_ms([&] { launch(); CHECK(cudaDeviceSynchronize()); }, 1)); }
  report_plain("WRONG: stopwatch around the launch alone", median(a)); report_plain("stopwatch, launch and wait", median(b)); report_plain("two events on the card", right);
  printf("1,073,741,824 bytes read and as many written in the wrong time would be %.0f thousand GB per second; the card's memory gives 1.7\n", 8.0 * n / median(a) / 1e9);
}
