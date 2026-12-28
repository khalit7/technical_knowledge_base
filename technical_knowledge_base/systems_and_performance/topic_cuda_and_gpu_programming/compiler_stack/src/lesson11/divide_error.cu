// Lesson 11: how far a float division x / y is from the best possible float, over many pairs; built as always and with -use_fast_math. The reference is the processor's division in 64 bits, rounded to float.
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <random>
#include <vector>
#include <cuda_runtime.h>
#define CHECK(call) if (cudaError_t e = (call)) { printf("%s: %s\n", #call, cudaGetErrorString(e)); exit(1); }
__global__ void divide(const float* x, const float* y, float* z, int n) { int i = blockIdx.x * blockDim.x + threadIdx.x; if (i < n) z[i] = x[i] / y[i]; }
int main() {
  const int n = 1 << 25; std::vector<float> x(n), y(n), z(n); std::mt19937 g(1); std::uniform_real_distribution<float> u(0.001f, 1000.0f);
  for (int i = 0; i < n; i++) { x[i] = u(g); y[i] = u(g); }
  float *cx, *cy, *cz; CHECK(cudaMalloc(&cx, 4L * n)); CHECK(cudaMalloc(&cy, 4L * n)); CHECK(cudaMalloc(&cz, 4L * n));
  CHECK(cudaMemcpy(cx, x.data(), 4L * n, cudaMemcpyHostToDevice)); CHECK(cudaMemcpy(cy, y.data(), 4L * n, cudaMemcpyHostToDevice));
  divide<<<n / 256, 256>>>(cx, cy, cz, n); CHECK(cudaGetLastError()); CHECK(cudaMemcpy(z.data(), cz, 4L * n, cudaMemcpyDeviceToHost));
  long c[4] = {0}; double worst = 0;
  for (int i = 0; i < n; i++) { float w = (float)((double)x[i] / y[i]); int a, b; memcpy(&a, &w, 4); memcpy(&b, &z[i], 4); int d = abs(a - b); c[d < 3 ? d : 3]++; worst = fmax(worst, fabs(((double)z[i] - w) / w)); }
  printf("%d pairs | the best float %.1f %% | next to it %.1f %% | two away %.2f %% | more %ld | largest relative distance %.2g\n", n, 100.0 * c[0] / n, 100.0 * c[1] / n, 100.0 * c[2] / n, c[3], worst);
}
