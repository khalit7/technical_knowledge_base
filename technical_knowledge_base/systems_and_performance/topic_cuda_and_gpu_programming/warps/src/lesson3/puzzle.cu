#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>

#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

__global__ void arms(const float* x, float* y, int n,
                     int steps_a, int steps_b) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) {
    float v = x[i];
    if (v > 0) {
      for (int k = 0; k < steps_a; k++) v = v * 0.99f + 0.01f;   // arm A
    } else {
      for (int k = 0; k < steps_b; k++) v = v * 0.98f - 0.03f;   // arm B
    }
    y[i] = v;
  }
}

// the time on the processor's clock, in microseconds
double now() {
  return std::chrono::duration<double, std::micro>(std::chrono::steady_clock::now().time_since_epoch()).count();
}

int main() {
  const int n = 67108864;                                 // 262,144 thread blocks of 256; x and y take 268 MB each
  float *x = (float*)malloc(n * sizeof(float));           // malloc reserves in the processor's memory
  float *y = (float*)malloc(n * sizeof(float));
  float *cx, *cy;
  CHECK(cudaMalloc(&cx, n * sizeof(float)));
  CHECK(cudaMalloc(&cy, n * sizeof(float)));

  float a = 0.5f, b = -0.5f;                              // the two right answers, calculated by the processor
  for (int k = 0; k < 500; k++) { a = a * 0.99f + 0.01f; b = b * 0.98f - 0.03f; }

  for (int same = 1; same <= 128; same = same * 2) {      // how many neighbours have the same sign: 1, 2, 4, ... 128
    for (int i = 0; i < n; i++) x[i] = (i / same) % 2 == 0 ? 0.5f : -0.5f;
    CHECK(cudaMemcpy(cx, x, n * sizeof(float), cudaMemcpyHostToDevice));

    double t[121];                                        // 100 launches to warm up, then 21 that count
    for (int k = 0; k < 121; k++) {
      double start = now();
      arms<<<n / 256, 256>>>(cx, cy, n, 500, 500);
      CHECK(cudaGetLastError());
      CHECK(cudaDeviceSynchronize());                     // wait until the kernel is done
      t[k] = now() - start;
    }
    std::sort(t + 100, t + 121);

    CHECK(cudaMemcpy(y, cy, n * sizeof(float), cudaMemcpyDeviceToHost));
    int wrong = 0;
    for (int i = 0; i < n; i++) if (fabsf(y[i] - (x[i] > 0 ? a : b)) > 0.00001f) wrong++;
    printf("%3d alike in a row: %5.0f us, wrong: %d\n", same, t[110], wrong);
  }
  CHECK(cudaFree(cx));
  CHECK(cudaFree(cy));
}
