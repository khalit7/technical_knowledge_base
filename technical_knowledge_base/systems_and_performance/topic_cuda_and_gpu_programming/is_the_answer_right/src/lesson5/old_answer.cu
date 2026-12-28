// A test that a kernel passes without having run: y still holds the answer of the launch before. The cure: NaN in y first.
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
  float x[n], y[n], *cx, *cy;
  for (int i = 0; i < n; i++) x[i] = i * 0.5f;
  CHECK(cudaMalloc(&cx, n * sizeof(float)));
  CHECK(cudaMalloc(&cy, n * sizeof(float)));
  CHECK(cudaMemcpy(cx, x, n * sizeof(float), cudaMemcpyHostToDevice));
  square<<<(n + 255) / 256, 256>>>(cx, cy, n);             // the old launch: right
  CHECK(cudaGetLastError());
  for (int test = 1; test <= 2; test++) {
    if (test == 2) CHECK(cudaMemset(cy, 0xff, n * sizeof(float)));
    square<<<n / 1024, 1024>>>(cx, cy, n);                 // the new launch. WRONG on purpose: 1000 / 1024 = 0 thread blocks, and nobody asks for the error
    CHECK(cudaMemcpy(y, cy, n * sizeof(float), cudaMemcpyDeviceToHost));
    int wrong = 0;
    for (int i = 0; i < n; i++) if (y[i] != x[i] * x[i]) wrong++;
    printf("test %d: y[5] = %g, wrong: %d of %d\n", test, y[5], wrong, n);
  }
  printf("the error nobody asked for: %s\n", cudaGetErrorString(cudaGetLastError()));
}
