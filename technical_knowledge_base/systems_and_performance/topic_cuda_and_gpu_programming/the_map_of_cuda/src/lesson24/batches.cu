// WRONG on purpose: the second launch is refused, and nobody asks
// Halves the scores of two batches: one thread block for each text, one thread for each score.
#include <cstdio>
#include <cuda_runtime.h>

__global__ void half_of(const float* x, float* y) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  y[i] = x[i] * 0.5f;
}

const int texts = 64, most = texts * 2048;
static float x[most], y[most];

int main() {
  float *cx, *cy;
  cudaMalloc(&cx, most * sizeof(float));
  cudaMalloc(&cy, most * sizeof(float));

  for (int batch = 1; batch <= 2; batch++) {
    int length = batch * 1024;                                  // batch 1: 1,024 scores for each text, batch 2: 2,048
    for (int i = 0; i < most; i++) x[i] = batch * 10 + i % 7;   // batch 1 begins with 10, batch 2 with 20
    cudaMemcpy(cx, x, most * sizeof(float), cudaMemcpyHostToDevice);
    half_of<<<texts, length>>>(cx, cy);
    cudaMemcpy(y, cy, most * sizeof(float), cudaMemcpyDeviceToHost);
    printf("batch %d: scores %g %g %g   halves %g %g %g\n", batch, x[0], x[1], x[2], y[0], y[1], y[2]);
  }
}
