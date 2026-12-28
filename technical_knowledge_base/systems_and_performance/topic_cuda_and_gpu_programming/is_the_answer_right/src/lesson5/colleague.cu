// The combined problem of part 1: a sum with three mistakes that passes its author's test. Then the repaired one.
#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>
#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

__global__ void add_all(const float* x, float* total, int n) {
  __shared__ float s[256];
  int t = threadIdx.x, i = blockIdx.x * 256 + t;
  s[t] = i < n ? x[i] : 0;
  for (int half = 128; half > 0; half /= 2) {
    __syncthreads();
    if (t < half) s[t] += s[t + half];
  }
  if (t == 0) total[0] = total[0] + s[0];
}

__global__ void repaired(const float* x, float* total, int n) {
  __shared__ float s[256];
  int t = threadIdx.x, i = blockIdx.x * 256 + t;
  s[t] = i < n ? x[i] : 0;
  for (int half = 128; half > 0; half /= 2) {
    __syncthreads();
    if (t < half) s[t] += s[t + half];
  }
  if (t == 0) atomicAdd(total, s[0]);
}

float *cx, *ctotal;                                        // two places on the card, known to all functions
float colleague(int n) {
  float total;
  add_all<<<n / 256, 256>>>(cx, ctotal, n);
  CHECK(cudaGetLastError());
  CHECK(cudaMemcpy(&total, ctotal, sizeof(float), cudaMemcpyDeviceToHost));
  return total;
}
float right(int n) {
  float total;
  CHECK(cudaMemset(ctotal, 0, sizeof(float)));
  repaired<<<(n + 255) / 256, 256>>>(cx, ctotal, n);
  CHECK(cudaGetLastError());
  CHECK(cudaMemcpy(&total, ctotal, sizeof(float), cudaMemcpyDeviceToHost));
  return total;
}
int main(int count, char** word) {
  const int most = 1000;
  float x[most];
  for (int i = 0; i < most; i++) x[i] = 1;                 // all losses are 1: the sum of n losses is n
  CHECK(cudaMalloc(&cx, most * sizeof(float)));
  CHECK(cudaMalloc(&ctotal, sizeof(float)));
  CHECK(cudaMemset(ctotal, 0, sizeof(float)));
  CHECK(cudaMemcpy(cx, x, most * sizeof(float), cudaMemcpyHostToDevice));
  for (int k = 0; k < 2; k++) {
    float (*f)(int) = k ? right : colleague;
    printf("%s: 256 ones: %g", k ? "repaired" : "colleague", f(256));
    printf(", again: %g", f(256));
    if (!k) CHECK(cudaMemset(ctotal, 0, sizeof(float)));
    printf(", 512 ones: %g", f(512));
    if (!k) CHECK(cudaMemset(ctotal, 0, sizeof(float)));
    printf(", 1000 ones: %g\n", f(1000));
  }
}
