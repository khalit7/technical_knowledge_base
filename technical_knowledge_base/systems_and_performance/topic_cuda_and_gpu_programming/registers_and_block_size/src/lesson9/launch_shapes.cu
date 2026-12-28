#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>

#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

__global__ void fill(float* x, int n) {               // 0, 0.5, 1, ... 499.5, and again from 0
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) x[i] = (i % 1000) * 0.5f;
}

// the threads share the n numbers, however many threads there are
__global__ void square_all(const float* x, float* y, int n) {
  int threads = gridDim.x * blockDim.x;
  int me = blockIdx.x * blockDim.x + threadIdx.x;
  for (int i = me; i < n; i += threads) y[i] = x[i] * x[i];
}

int main() {
  const int n = 268435456;                            // x and y take 1.07 GB each, on the card and here
  float *cx, *cy, *y = new float[n];
  CHECK(cudaMalloc(&cx, n * sizeof(float)));
  CHECK(cudaMalloc(&cy, n * sizeof(float)));
  fill<<<n / 256, 256>>>(cx, n);
  CHECK(cudaGetLastError());
  cudaEvent_t a, b;
  CHECK(cudaEventCreate(&a));
  CHECK(cudaEventCreate(&b));

  int shapes[5][2] = {{170, 32}, {170, 256}, {170, 1024}, {1048576, 256}, {8388608, 32}};
  for (int s = 0; s < 5; s++) {
    int blocks = shapes[s][0], size = shapes[s][1];
    CHECK(cudaMemset(cy, 255, n * sizeof(float)));    // NaN everywhere: no old answers
    float ms[121];
    for (int k = 0; k < 121; k++) {                   // 100 launches to warm up, 21 that count
      CHECK(cudaEventRecord(a));
      square_all<<<blocks, size>>>(cx, cy, n);
      CHECK(cudaGetLastError());
      CHECK(cudaEventRecord(b));
      CHECK(cudaEventSynchronize(b));
      CHECK(cudaEventElapsedTime(&ms[k], a, b));
    }
    std::sort(ms + 100, ms + 121);

    CHECK(cudaMemcpy(y, cy, n * sizeof(float), cudaMemcpyDeviceToHost));
    int wrong = 0;
    for (int i = 0; i < n; i++) {
      float x = (i % 1000) * 0.5f;
      if (!(y[i] == x * x)) wrong++;                  // NaN counts as wrong
    }
    printf("%7d thread blocks of %4d: %7.0f us, %d wrong\n", blocks, size, ms[110] * 1000, wrong);
  }
  CHECK(cudaFree(cx));
  CHECK(cudaFree(cy));
  delete[] y;
}
