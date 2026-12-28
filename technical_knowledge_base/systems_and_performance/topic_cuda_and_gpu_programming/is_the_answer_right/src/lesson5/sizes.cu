// Which size finds which mistake? One right sum and wrong ones, against a loop in 64 bits. Every number is between 1 and 5.
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <cuda_runtime.h>
#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

// right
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
// WRONG on purpose: no test i < n
__global__ void sum_no_if(const float* x, float* total, int n) {
  __shared__ float s[256];
  int t = threadIdx.x, i = blockIdx.x * 256 + t;
  s[t] = x[i];
  for (int half = 128; half > 0; half /= 2) {
    __syncthreads();
    if (t < half) s[t] += s[t + half];
  }
  if (t == 0) atomicAdd(total, s[0]);
}
// WRONG on purpose: the thread blocks add with an ordinary addition
__global__ void sum_race(const float* x, float* total, int n) {
  __shared__ float s[256];
  int t = threadIdx.x, i = blockIdx.x * 256 + t;
  s[t] = i < n ? x[i] : 0;
  for (int half = 128; half > 0; half /= 2) {
    __syncthreads();
    if (t < half) s[t] += s[t + half];
  }
  if (t == 0) total[0] = total[0] + s[0];
}
// one atomic addition per number
__global__ void sum_atomic(const float* x, float* total, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) atomicAdd(total, x[i]);
}

int main() {
  const int most = 150000000 + 256;                        // room behind the largest size: a read past n finds numbers, not foreign memory
  float *x = new float[most], *cx, *ctotal, total;
  for (int i = 0; i < most; i++) x[i] = 1 + 4 * (rand() / (float)RAND_MAX);
  CHECK(cudaMalloc(&cx, most * sizeof(float)));
  CHECK(cudaMalloc(&ctotal, sizeof(float)));
  CHECK(cudaMemcpy(cx, x, most * sizeof(float), cudaMemcpyHostToDevice));
  for (int n : {0, 1, 255, 256, 257, 512, 1000, 1000000, 150000000}) {
    double want = 0;
    for (int i = 0; i < n; i++) want += x[i];
    printf("n %d | reference %.4f", n, want);
    for (int k = 0; k < 5; k++) {
      int blocks = (n + 255) / 256;
      if (k == 1) blocks = n / 256;                        // WRONG on purpose: rounds down
      CHECK(cudaMemset(ctotal, 0, sizeof(float)));
      if (k <= 1) sum<<<blocks, 256>>>(cx, ctotal, n);
      if (k == 2) sum_no_if<<<blocks, 256>>>(cx, ctotal, n);
      if (k == 3) sum_race<<<blocks, 256>>>(cx, ctotal, n);
      if (k == 4) sum_atomic<<<blocks, 256>>>(cx, ctotal, n);
      cudaError_t e = cudaGetLastError();
      CHECK(cudaMemcpy(&total, ctotal, sizeof(float), cudaMemcpyDeviceToHost));
      const char* name[] = {"right", "rounds down", "no if", "race", "atomic"};
      printf(" | %s %.4f", name[k], total);
      if (e) printf(" (%s)", cudaGetErrorString(e)); else printf(" (%.2g)", fabs(total - want) / (want > 0 ? want : 1));
    }
    printf("\n");
  }
}
