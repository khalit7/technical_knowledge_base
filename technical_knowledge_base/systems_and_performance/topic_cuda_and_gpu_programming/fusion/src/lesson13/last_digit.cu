// a multiplication in one kernel, an addition in the next; joined, the compiler makes one instruction of them that rounds once
#include "bench.h"
__global__ void times(const float* x, float* y, int n) { int i = blockIdx.x * blockDim.x + threadIdx.x; if (i < n) y[i] = x[i] * 0.3f; }
__global__ void plus(const float* x, float* y, int n) { int i = blockIdx.x * blockDim.x + threadIdx.x; if (i < n) y[i] = x[i] + 0.7f; }
__global__ void times_plus(const float* x, float* y, int n) { int i = blockIdx.x * blockDim.x + threadIdx.x; if (i < n) y[i] = x[i] * 0.3f + 0.7f; }
int main() { const int n = 1048576; std::vector<float> h(n), p(n), q(n); for (int i = 0; i < n; i++) h[i] = i * 7 % 1000 * 0.01f; float *x = card(n), *a = card(n), *y = card(n); CHECK(cudaMemcpy(x, h.data(), n * 4, cudaMemcpyHostToDevice));
  times<<<n / 256, 256>>>(x, a, n); plus<<<n / 256, 256>>>(a, y, n); CHECK(cudaMemcpy(p.data(), y, n * 4, cudaMemcpyDeviceToHost)); times_plus<<<n / 256, 256>>>(x, y, n); CHECK(cudaMemcpy(q.data(), y, n * 4, cudaMemcpyDeviceToHost));
  int unlike = 0; double d = 0; for (int i = 0; i < n; i++) unlike += p[i] != q[i], d = std::max(d, (double)fabsf(p[i] - q[i]) / p[i]); printf("%d of %d differ, by at most %.1e of the result\n", unlike, n, d); return 0; }
