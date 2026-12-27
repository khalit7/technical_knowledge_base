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

int main() {
  const int n = 1000;
  float x[n], y[n];
  for (int i = 0; i < n; i++) x[i] = i * 0.5f;

  float *cx, *cy;
  CHECK(cudaMalloc(&cx, n * sizeof(float)));
  CHECK(cudaMalloc(&cy, n * sizeof(float)));
  CHECK(cudaMemcpy(cx, x, n * sizeof(float), cudaMemcpyHostToDevice));
  square<<<4, 256>>>(cx, cy, n);
  CHECK(cudaGetLastError());
  CHECK(cudaMemcpy(y, cy, n * sizeof(float), cudaMemcpyDeviceToHost));

  int wrong = 0;
  for (int i = 0; i < n; i++) if (y[i] != x[i] * x[i]) wrong++;
  printf("%g squared: %g\n", x[5], y[5]);
  printf("wrong: %d of %d\n", wrong, n);
  CHECK(cudaFree(cx));
  CHECK(cudaFree(cy));
}
