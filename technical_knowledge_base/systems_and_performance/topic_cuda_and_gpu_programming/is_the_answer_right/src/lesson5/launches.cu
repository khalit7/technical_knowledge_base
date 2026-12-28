// Three launches, the second with address 0: which question reports the error?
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
  const int n = 384;
  float x[512], *cx, *cy;
  for (int i = 0; i < 512; i++) x[i] = i * 0.5f;
  CHECK(cudaMalloc(&cx, 512 * sizeof(float)));
  CHECK(cudaMalloc(&cy, 512 * sizeof(float)));
  CHECK(cudaMemcpy(cx, x, 512 * sizeof(float), cudaMemcpyHostToDevice));
  float* nowhere = nullptr;
  square<<<2, 256>>>(cx, cy, n);      printf("1: %s\n", cudaGetErrorString(cudaGetLastError()));
  square<<<2, 256>>>(nowhere, cy, n); printf("2: %s\n", cudaGetErrorString(cudaGetLastError()));
  square<<<2, 256>>>(cx, cy, n);      printf("3: %s\n", cudaGetErrorString(cudaGetLastError()));
  printf("wait: %s\n", cudaGetErrorString(cudaDeviceSynchronize()));
}
