#include <cstdio>
#include <cuda_runtime.h>

__global__ void square(const float* x, float* y, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) y[i] = x[i] * x[i];
}

int main() {
  const int n = 1000;
  float x[n], y[n];
  for (int i = 0; i < n; i++) x[i] = i * 0.5f;

  float *cx, *cy;
  cudaMalloc(&cx, n * sizeof(float));
  cudaMalloc(&cy, n * sizeof(float));
  cudaMemcpy(cx, x, n * sizeof(float), cudaMemcpyHostToDevice);
  square<<<4, 256>>>(cx, cy, n);
  cudaMemcpy(y, cy, n * sizeof(float), cudaMemcpyDeviceToHost);

  int wrong = 0;
  for (int i = 0; i < n; i++) if (y[i] != x[i] * x[i]) wrong++;
  printf("%g squared: %g\n", x[5], y[5]);
  printf("wrong: %d of %d\n", wrong, n);
  cudaFree(cx);
  cudaFree(cy);
}
