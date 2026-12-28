// Halves the scores of two batches. Every call is asked, and no thread block is larger than 1,024 threads.
#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>

#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

__global__ void half_of(const float* x, float* y) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  y[i] = x[i] * 0.5f;
}

const int texts = 64, most = texts * 2048;
static float x[most], y[most];

int main() {
  float *cx, *cy;
  CHECK(cudaMalloc(&cx, most * sizeof(float)));
  CHECK(cudaMalloc(&cy, most * sizeof(float)));

  for (int batch = 1; batch <= 2; batch++) {
    int length = batch * 1024;
    for (int i = 0; i < most; i++) x[i] = batch * 10 + i % 7;
    CHECK(cudaMemcpy(cx, x, most * sizeof(float), cudaMemcpyHostToDevice));
    half_of<<<texts * length / 256, 256>>>(cx, cy);             // 256 threads each, as many thread blocks as it takes
    CHECK(cudaGetLastError());
    CHECK(cudaMemcpy(y, cy, most * sizeof(float), cudaMemcpyDeviceToHost));
    printf("batch %d: scores %g %g %g   halves %g %g %g\n", batch, x[0], x[1], x[2], y[0], y[1], y[2]);
  }
}
