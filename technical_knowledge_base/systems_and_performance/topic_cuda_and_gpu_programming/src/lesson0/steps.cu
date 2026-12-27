// The copies are paid once: how long do 1, 5, 8, 9, 10, 100 steps over one million numbers take, by loops and by kernels?
// A step stands for any simple operation: every step squares all numbers again (the same x, so that nothing grows).
#include "../world/kit.h"
__global__ void square(const float* x, float* y, int n) { int i = blockIdx.x * blockDim.x + threadIdx.x; if (i < n) y[i] = x[i] * x[i]; }
__attribute__((noinline)) void loop(const float* x, float* y, int n) { for (int i = 0; i < n; i++) y[i] = x[i] * x[i]; }
int main() {
  const int n = 1000000; std::vector<float> x = numbers(n), y(n), z(n); float *cx = on_card<float>(n), *cy = on_card<float>(n);
  for (int steps : {1, 5, 8, 9, 10, 100}) {
    double p = host_ms([&] { for (int s = 0; s < steps; s++) { loop(x.data(), y.data(), n); asm volatile("" ::: "memory"); } }, 41);
    double waited = host_ms([&] { CHECK(cudaMemcpy(cx, x.data(), 4 * n, cudaMemcpyHostToDevice)); for (int s = 0; s < steps; s++) { square<<<(n + 255) / 256, 256>>>(cx, cy, n); LAUNCHED(); CHECK(cudaDeviceSynchronize()); }
      CHECK(cudaMemcpy(z.data(), cy, 4 * n, cudaMemcpyDeviceToHost)); }, 41);
    double c = host_ms([&] { CHECK(cudaMemcpy(cx, x.data(), 4 * n, cudaMemcpyHostToDevice)); for (int s = 0; s < steps; s++) square<<<(n + 255) / 256, 256>>>(cx, cy, n); LAUNCHED();
      CHECK(cudaMemcpy(z.data(), cy, 4 * n, cudaMemcpyDeviceToHost)); }, 41);
    printf("steps %3d | loops %8.1f us | copy, kernels, copy back %8.1f us | the same, waiting after each kernel %8.1f us | largest difference %g\n", steps, p * 1e3, c * 1e3, waited * 1e3, largest_difference(z, y));
  }
}
