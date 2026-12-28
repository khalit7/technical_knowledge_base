// The combined problem: each thread block of 128 threads subtracts the mean of its row of 128 scores.
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>

#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

__global__ void center_slow(const float* x, float* y) {
  __shared__ float s[12288];                                    // room for the longest row that we may ever have
  int t = threadIdx.x, i = blockIdx.x * 128 + t;
  s[t] = x[i];
  __syncthreads();
  float sum = 0;
  for (int k = 0; k < 128; k++) sum += s[k];
  y[i] = s[t] - sum / 128;
}

__global__ void center(const float* x, float* y) {
  __shared__ float s[128];
  int t = threadIdx.x, i = blockIdx.x * 128 + t;
  s[t] = x[i];
  __syncthreads();
  float sum = 0;
  for (int k = 0; k < 128; k++) sum += s[k];
  y[i] = s[t] - sum / 128;
}

__global__ void nothing(const float* x, float* y) {}

int main(int count, char**) {
  const int n = 134217728, rows = n / 128;
  float *x = new float[n], *y = new float[n], *cx, *cy;
  for (int i = 0; i < n; i++) x[i] = i * 7 % 1000 * 0.01f;
  CHECK(cudaMalloc(&cx, n * sizeof(float)));
  CHECK(cudaMalloc(&cy, n * sizeof(float)));
  CHECK(cudaMemcpy(cx, x, n * sizeof(float), cudaMemcpyHostToDevice));
  const char* names[] = {"center_slow", "center", "nothing"};
  if (count > 1) {                                              // ./room once: for the profiler
    center_slow<<<rows, 128>>>(cx, cy);
    center<<<rows, 128>>>(cx, cy);
    CHECK(cudaGetLastError());
    CHECK(cudaDeviceSynchronize());
    return 0;
  }
  cudaEvent_t a, b;
  CHECK(cudaEventCreate(&a));
  CHECK(cudaEventCreate(&b));
  for (int k = 0; k < 3; k++) {
    float us[21];
    CHECK(cudaMemset(cy, 0xff, n * sizeof(float)));
    for (int launch = 0; launch < 121; launch++) {
      CHECK(cudaEventRecord(a));
      if (k == 0) center_slow<<<rows, 128>>>(cx, cy);
      if (k == 1) center<<<rows, 128>>>(cx, cy);
      if (k == 2) nothing<<<rows, 128>>>(cx, cy);
      CHECK(cudaGetLastError());
      CHECK(cudaEventRecord(b));
      CHECK(cudaEventSynchronize(b));
      float ms;
      CHECK(cudaEventElapsedTime(&ms, a, b));
      if (launch >= 100) us[launch - 100] = ms * 1000;
    }
    std::sort(us, us + 21);
    int wrong = 0;
    if (k < 2) {
      CHECK(cudaMemcpy(y, cy, n * sizeof(float), cudaMemcpyDeviceToHost));
      for (int r = 0; r < rows; r += 97) {
        double sum = 0;
        for (int c = 0; c < 128; c++) sum += x[r * 128 + c];
        for (int c = 0; c < 128; c++) if (!(std::abs(y[r * 128 + c] - (x[r * 128 + c] - sum / 128)) < 1e-4)) wrong++;
      }
    }
    printf("%s: %.0f us, wrong: %d\n", names[k], us[10], wrong);
  }
}
