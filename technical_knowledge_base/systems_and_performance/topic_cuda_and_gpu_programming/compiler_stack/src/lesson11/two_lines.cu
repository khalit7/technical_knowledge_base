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

__global__ void one(const float* x, float* y, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) {
    float v = x[i];
    for (int k = 0; k < 16; k++) v = v * 0.99f + 0.01f;
    y[i] = v;
  }
}

__global__ void two(const float* x, float* y, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) {
    float v = x[i];
    for (int k = 0; k < 16; k++) v = v * 0.99 + 0.01;
    y[i] = v;
  }
}

// the time on the processor's clock, in microseconds
double now() {
  return std::chrono::duration<double, std::micro>(std::chrono::steady_clock::now().time_since_epoch()).count();
}

int main() {
  const int n = 67108864;                                 // 262,144 thread blocks of 256; x and y take 268 MB each
  float *x = (float*)malloc(n * sizeof(float));
  float *y = (float*)malloc(n * sizeof(float));
  float *cx, *cy;
  CHECK(cudaMalloc(&cx, n * sizeof(float)));
  CHECK(cudaMalloc(&cy, n * sizeof(float)));
  for (int i = 0; i < n; i++) x[i] = i % 7 * 0.5f;        // 0, 0.5, 1, ... 3
  CHECK(cudaMemcpy(cx, x, n * sizeof(float), cudaMemcpyHostToDevice));

  for (int kernel = 1; kernel <= 2; kernel++) {
    double t[121];                                        // 100 launches to warm up, then 21 that count
    for (int k = 0; k < 121; k++) {
      double start = now();
      if (kernel == 1) one<<<n / 256, 256>>>(cx, cy, n);
      else two<<<n / 256, 256>>>(cx, cy, n);
      CHECK(cudaGetLastError());
      CHECK(cudaDeviceSynchronize());                     // wait until the kernel is done
      t[k] = now() - start;
    }
    std::sort(t + 100, t + 121);
    CHECK(cudaMemcpy(y, cy, n * sizeof(float), cudaMemcpyDeviceToHost));
    printf("kernel %s: %5.0f us, 0.5 became %.8f\n", kernel == 1 ? "one" : "two", t[110], y[1]);
  }
  CHECK(cudaFree(cx));
  CHECK(cudaFree(cy));
}
