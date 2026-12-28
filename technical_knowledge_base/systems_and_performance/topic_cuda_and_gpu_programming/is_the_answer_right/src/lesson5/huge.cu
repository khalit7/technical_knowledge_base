// 150,000,000 losses: how far from the reference does the right kernel land? 6 random inputs, 20 launches each.
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <cuda_runtime.h>
#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

__global__ void sum(const float* x, float* total, int n) {
  __shared__ float s[256];
  int t = threadIdx.x, i = blockIdx.x * 256 + t;
  s[t] = i < n ? x[i] : 0;
  for (int half = 128; half > 0; half /= 2) {
    __syncthreads();
    if (t < half) s[t] += s[t + half];
  }
  if (t == 0) atomicAdd(total, s[0]);
}

int main() {
  const int n = 150000000;
  float *x = new float[n], *cx, *ctotal, total;
  double most = 0;
  CHECK(cudaMalloc(&cx, n * sizeof(float)));
  CHECK(cudaMalloc(&ctotal, sizeof(float)));
  for (int input = 0; input <= 5; input++) {
    double want = 0, low = 1, high = 0;
    unsigned z = input * 7919 + 1;                         // a small generator, quicker than rand()
    for (int i = 0; i < n; i++) { z = z * 1664525u + 1013904223u; x[i] = 1 + 4 * ((z >> 8) / 16777216.f); want += x[i]; }
    CHECK(cudaMemcpy(cx, x, n * sizeof(float), cudaMemcpyHostToDevice));
    for (int launch = 0; launch < 20; launch++) {
      CHECK(cudaMemset(ctotal, 0, sizeof(float)));
      sum<<<(n + 255) / 256, 256>>>(cx, ctotal, n);
      CHECK(cudaGetLastError());
      CHECK(cudaMemcpy(&total, ctotal, sizeof(float), cudaMemcpyDeviceToHost));
      double d = fabs(total - want) / want;
      low = fmin(low, d); high = fmax(high, d);
    }
    most = fmax(most, high);
    printf("input %d: relative difference %.2g to %.2g\n", input, low, high);
  }
  printf("largest %.2g | one thread block missing %.2g\n", most, 256.0 / n);
}
