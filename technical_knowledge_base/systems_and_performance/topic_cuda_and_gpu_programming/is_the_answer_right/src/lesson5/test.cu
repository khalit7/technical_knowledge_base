// The complete test of section 1, for one size. printed.py takes it from the page, with every change that the lesson describes; routine.cu is the result.
#include <cstdio>
#include <cstdlib>
#include <cmath>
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
  float x[n], y[n], *cx, *cy;
  CHECK(cudaMalloc(&cx, n * sizeof(float)));
  CHECK(cudaMalloc(&cy, n * sizeof(float)));
  // 1. the inputs: made once, copied to the card
  for (int i = 0; i < n; i++) x[i] = i * 0.5f;
  CHECK(cudaMemcpy(cx, x, n * sizeof(float), cudaMemcpyHostToDevice));
  // 2. spoil the output
  CHECK(cudaMemset(cy, 0xff, n * sizeof(float)));
  // 3. launch, and ask for the error
  square<<<(n + 255) / 256, 256>>>(cx, cy, n);
  CHECK(cudaGetLastError());
  // 4. copy back
  CHECK(cudaMemcpy(y, cy, n * sizeof(float), cudaMemcpyDeviceToHost));
  // 5. compare with the reference
  int wrong = 0;
  for (int i = 0; i < n; i++) {
    float want = x[i] * x[i];
    if (y[i] != want) wrong++;
  }
  printf("y[5] = %g, wrong: %d of %d\n", y[5], wrong, n);
}
