// Whole numbers whose sum stays below 16,777,216 are added without rounding: 1,000,000 losses of 1 to 5, 200 launches, and 200 with one number left out. Then thread blocks of 128 with the race of section 3.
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
__global__ void race128(const float* x, float* total, int n) {   // WRONG on purpose: the blocks add with an ordinary addition
  __shared__ float s[128];
  int t = threadIdx.x, i = blockIdx.x * 128 + t;
  s[t] = i < n ? x[i] : 0;
  for (int half = 64; half > 0; half /= 2) {
    __syncthreads();
    if (t < half) s[t] += s[t + half];
  }
  if (t == 0) total[0] = total[0] + s[0];
}
int main() {
  const int n = 1000000;
  float *x = new float[n], *cx, *ctotal, total;
  double want = 0;
  for (int i = 0; i < n; i++) want += x[i] = 1 + rand() % 5;
  CHECK(cudaMalloc(&cx, n * sizeof(float)));
  CHECK(cudaMalloc(&ctotal, sizeof(float)));
  int same = 0, seen = 0;
  for (int k = 0; k < 400; k++) {
    int lost = rand() % n; float old = x[lost];
    if (k % 2) x[lost] = 0;                              // every second launch: one loss is missing
    CHECK(cudaMemcpy(cx, x, n * sizeof(float), cudaMemcpyHostToDevice)); x[lost] = old;
    CHECK(cudaMemset(ctotal, 0, sizeof(float)));
    sum<<<(n + 255) / 256, 256>>>(cx, ctotal, n);
    CHECK(cudaGetLastError());
    CHECK(cudaMemcpy(&total, ctotal, sizeof(float), cudaMemcpyDeviceToHost));
    if (k % 2) seen += total != want; else same += total == want;
  }
  printf("whole losses, n %d, sum %.0f: equal to the reference in %d of 200 launches, one lost number seen in %d of 200\n", n, want, same, seen);
  CHECK(cudaMemcpy(cx, x, n * sizeof(float), cudaMemcpyHostToDevice));
  for (int m : {128, 129, 256}) {
    double w = 0; int right = 0; for (int i = 0; i < m; i++) w += x[i];
    for (int k = 0; k < 20; k++) {
      CHECK(cudaMemset(ctotal, 0, sizeof(float))); race128<<<(m + 127) / 128, 128>>>(cx, ctotal, m); CHECK(cudaGetLastError());
      CHECK(cudaMemcpy(&total, ctotal, sizeof(float), cudaMemcpyDeviceToHost)); right += total == w;
    }
    printf("thread blocks of 128, the race, n %d: right %d of 20\n", m, right);
  }
}
