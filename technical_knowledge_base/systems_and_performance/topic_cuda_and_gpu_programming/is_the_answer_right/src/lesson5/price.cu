// What the checkers cost in time: launch, wait, look at the clock; the middle of 21 launches, for two kernels.
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>
#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

__global__ void square(const float* x, float* y, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) y[i] = x[i] * x[i];
}
__global__ void sum(const float* x, float* total, int n) {
  __shared__ float s[256];
  int t = threadIdx.x, i = blockIdx.x * 256 + t;
  s[t] = i < n ? x[i] : 0;
  for (int half = 128; half > 0; half /= 2) {
    __syncthreads();
    if (t < half) s[t] += s[t + half];
  }
  if (t == 0) atomicAdd(total, s[0]);
}

double now() { return std::chrono::duration<double, std::micro>(std::chrono::steady_clock::now().time_since_epoch()).count(); }
int main() {
  const int n = 1048576;
  float *cx, *cy, *total;
  CHECK(cudaMalloc(&cx, n * sizeof(float)));
  CHECK(cudaMalloc(&cy, n * sizeof(float)));
  CHECK(cudaMalloc(&total, sizeof(float)));
  CHECK(cudaMemset(cx, 0, n * sizeof(float)));
  CHECK(cudaMemset(total, 0, sizeof(float)));
  for (int k = 0; k < 2; k++) {
    double t[24];
    for (int r = 0; r < 24; r++) {                         // the first three warm up
      CHECK(cudaDeviceSynchronize());
      double start = now();
      if (k == 0) square<<<n / 256, 256>>>(cx, cy, n); else sum<<<n / 256, 256>>>(cx, total, n);
      CHECK(cudaDeviceSynchronize());
      t[r] = now() - start;
    }
    std::sort(t + 3, t + 24);
    printf("%s %.1f us  ", k == 0 ? "square" : "sum", t[13]);
  }
  printf("\n");
}
