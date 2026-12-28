#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>

#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

__global__ void divide(const float* x, const float* y, float* z) {
  int i = threadIdx.x;
  z[i] = x[i] / y[i];
}

__global__ void multiply_subtract(const float* x, const float* y, const float* w, float* z) {
  int i = threadIdx.x;
  z[i] = x[i] * y[i] - w[i];
}

int main() {
  const int n = 4;
  float x[n] = {5, 0.1f, 1e-40f, 1}, y[n] = {3, 10, 1, 0}, w[n] = {15, 1, 0, 0}, z[n];
  float *cx, *cy, *cw, *cz;
  CHECK(cudaMalloc(&cx, sizeof(x)));
  CHECK(cudaMalloc(&cy, sizeof(y)));
  CHECK(cudaMalloc(&cw, sizeof(w)));
  CHECK(cudaMalloc(&cz, sizeof(z)));
  CHECK(cudaMemcpy(cx, x, sizeof(x), cudaMemcpyHostToDevice));
  CHECK(cudaMemcpy(cy, y, sizeof(y), cudaMemcpyHostToDevice));
  CHECK(cudaMemcpy(cw, w, sizeof(w), cudaMemcpyHostToDevice));

  divide<<<1, n>>>(cx, cy, cz);
  CHECK(cudaGetLastError());
  CHECK(cudaMemcpy(z, cz, sizeof(z), cudaMemcpyDeviceToHost));
  for (int i = 0; i < n; i++) printf("%g / %g = %.9g\n", x[i], y[i], z[i]);

  multiply_subtract<<<1, n>>>(cx, cy, cw, cz);
  CHECK(cudaGetLastError());
  CHECK(cudaMemcpy(z, cz, sizeof(z), cudaMemcpyDeviceToHost));
  printf("%g * %g - %g = %.9g\n", x[1], y[1], w[1], z[1]);
}
