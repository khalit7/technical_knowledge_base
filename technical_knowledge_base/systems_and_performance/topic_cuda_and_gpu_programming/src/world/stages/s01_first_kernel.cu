// Lesson 1: the square kernel, whole, without any helper: memory on the card, copy, launch, ask for the error, copy back.
#include <cstdio>
#include <cuda_runtime.h>

__global__ void square(const float* x, float* y, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) y[i] = x[i] * x[i];
}

int main() {
  const int n = 10;
  float x[n] = {1.5f, -2, 3, 0.5f, -4, 5, 2.5f, -1, 6, -3.5f}, y[n];

  float *cx, *cy;                                               // two addresses in the card's memory
  cudaMalloc(&cx, n * sizeof(float));                           // 40 bytes there
  cudaMalloc(&cy, n * sizeof(float));
  cudaMemcpy(cx, x, n * sizeof(float), cudaMemcpyHostToDevice); // copy
  square<<<3, 4>>>(cx, cy, n);                                  // launch: 3 thread blocks of 4 threads
  cudaError_t e = cudaGetLastError();                           // was the launch accepted?
  printf("launch: %s\n", cudaGetErrorString(e));
  e = cudaMemcpy(y, cy, n * sizeof(float), cudaMemcpyDeviceToHost); // waits for the kernel, then copies back
  printf("copy back: %s\n", cudaGetErrorString(e));

  for (int i = 0; i < n; i++) printf("%g -> %g\n", x[i], y[i]);
  cudaFree(cx); cudaFree(cy);
}
