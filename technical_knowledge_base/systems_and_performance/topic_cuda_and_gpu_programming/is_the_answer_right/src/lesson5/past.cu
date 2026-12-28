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
  if (i <= n) y[i] = x[i] * x[i];
}

int main() {
  const int n = 384;                          // 6 windows of 64 characters
  float x[512], y[n], bias[43];               // x has room for a full batch of 8 windows
  for (int i = 0; i < 512; i++) x[i] = i * 0.5f;
  for (int i = 0; i < 43; i++) bias[i] = 0.25f;

  float *cx, *cy, *cbias;
  CHECK(cudaMalloc(&cx, 512 * sizeof(float)));
  CHECK(cudaMalloc(&cy, n * sizeof(float)));
  CHECK(cudaMalloc(&cbias, 43 * sizeof(float)));
  CHECK(cudaMemcpy(cx, x, 512 * sizeof(float), cudaMemcpyHostToDevice));
  CHECK(cudaMemcpy(cbias, bias, 43 * sizeof(float), cudaMemcpyHostToDevice));

  square<<<(n + 255) / 256, 256>>>(cx, cy, n);
  CHECK(cudaGetLastError());
  CHECK(cudaMemcpy(y, cy, n * sizeof(float), cudaMemcpyDeviceToHost));

  int wrong = 0;
  for (int i = 0; i < n; i++) if (y[i] != x[i] * x[i]) wrong++;
  printf("wrong squares: %d of %d\n", wrong, n);

  CHECK(cudaMemcpy(bias, cbias, 43 * sizeof(float), cudaMemcpyDeviceToHost));
  printf("bias[0] was 0.25 and is now %g\n", bias[0]);
  CHECK(cudaFree(cx)); CHECK(cudaFree(cy)); CHECK(cudaFree(cbias));
}
