// CUB's sum, its scan and Thrust's sum beside a plain read, 134,217,728 float32 numbers. Lines: what | µs | 0 when right
#include "../../../src/world/kit.h"
#include <cub/device/device_reduce.cuh>
#include <cub/device/device_scan.cuh>
#include <thrust/execution_policy.h>
#include <thrust/reduce.h>
int main() {
  const int n = 1 << 27; std::vector<float> h(n); double right = 0; for (int i = 0; i < n; i++) { h[i] = i * 7 % 23 * 0.25f; right += h[i]; }
  float *x = to_card(h), *y = on_card<float>(n), *s = on_card<float>(1), *tmp; size_t bytes = 0;
  CHECK(cub::DeviceReduce::Sum(nullptr, bytes, x, s, n)); tmp = on_card<float>(bytes / 4 + 1);
  double us = 1e3 * card_ms([&] { cub::DeviceReduce::Sum(tmp, bytes, x, s, n); }); double got = to_host(s, 1)[0]; printf("cub sum, %zu bytes of extra room | %.2f | %d\n", bytes, us, !(std::fabs(got - right) <= 1e-6 * right));
  std::vector<double> t; float r = 0; for (int k = 0; k < 121; k++) { auto a = std::chrono::steady_clock::now(); r = thrust::reduce(thrust::device, x, x + n, 0.0f); t.push_back(std::chrono::duration<double, std::micro>(std::chrono::steady_clock::now() - a).count()); } t.erase(t.begin(), t.begin() + 100); printf("thrust sum, from call to answer on the processor | %.2f | %d\n", median(t), !(std::fabs(r - right) <= 1e-6 * right));
  size_t sb = 0; CHECK(cub::DeviceScan::InclusiveSum(nullptr, sb, x, y, n)); float* t2 = on_card<float>(sb / 4 + 1);
  us = 1e3 * card_ms([&] { cub::DeviceScan::InclusiveSum(t2, sb, x, y, n); }); got = to_host(y + n - 1, 1)[0]; printf("cub inclusive scan | %.2f | %d\n", us, !(std::fabs(got - right) <= 1e-5 * right));
}
