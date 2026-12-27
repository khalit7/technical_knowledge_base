// Section 7 and 8: three mistakes, and which line hears of them. ./errors 1: 2,048 threads per thread block. 2: address 0. 3: no mistake.
#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>

__global__ void square(const float* x, float* y, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) y[i] = x[i] * x[i];
}

int main(int, char** arg) {
  const int n = 1000, mistake = atoi(arg[1]);
  float x[n], y[n], *cx, *cy;
  for (int i = 0; i < n; i++) x[i] = i * 0.5f;
  cudaMalloc(&cx, n * sizeof(float));
  cudaMalloc(&cy, n * sizeof(float));
  cudaMemcpy(cx, x, n * sizeof(float), cudaMemcpyHostToDevice);

  if (mistake == 1) square<<<1, 2048>>>(cx, cy, n);
  if (mistake == 2) square<<<4, 256>>>(nullptr, cy, n);
  if (mistake == 3) square<<<4, 256>>>(cx, cy, n);

  printf("asked after the launch: %s\n", cudaGetErrorString(cudaGetLastError()));
  printf("copy back:              %s\n", cudaGetErrorString(cudaMemcpy(y, cy, n * sizeof(float), cudaMemcpyDeviceToHost)));
  float *more;
  printf("the next cudaMalloc:    %s\n", cudaGetErrorString(cudaMalloc(&more, 4)));
}
