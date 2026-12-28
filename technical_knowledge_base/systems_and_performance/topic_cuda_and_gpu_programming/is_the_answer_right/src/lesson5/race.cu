// Two wrong sums, launched again and again: how often does a test notice?
#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>
#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

// WRONG on purpose: every thread block adds its own sum with an ordinary addition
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
// WRONG on purpose: the barrier is missing
__global__ void sum_no_barrier(const float* x, float* total, int n) {
  __shared__ float s[256];
  int t = threadIdx.x, i = blockIdx.x * 256 + t;
  s[t] = i < n ? x[i] : 0;
  for (int half = 128; half > 0; half /= 2) {
    if (t < half) s[t] += s[t + half];
  }
  if (t == 0) atomicAdd(total, s[0]);
}
// right: with the barrier, and with an addition that nobody can interrupt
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

int main(int count, char** word) {
  const int most = 1000000;
  int which = atoi(word[1]), n = atoi(word[2]), change = atoi(word[3]), launches = atoi(word[4]);
  float *x = new float[most], *cx, *total, v;
  CHECK(cudaMalloc(&cx, most * sizeof(float)));
  CHECK(cudaMalloc(&total, sizeof(float)));
  int right = 0; double want = 0;
  printf("%s, %d numbers, %d thread blocks, %s:", which == 0 ? "race" : which == 1 ? "no barrier" : "right kernel", n, (n + 255) / 256, change == 3 ? "random whole numbers" : change == 2 ? "all zeros" : change ? "other numbers each time" : "the same numbers each time");
  for (int r = 0; r < launches; r++) {
    int value = change == 2 ? 0 : change ? r + 1 : 1;      // all ones each time, or all zeros, or first all ones, then all twos, all threes, ...
    if (r == 0 || change) {
      want = 0;
      for (int i = 0; i < n; i++) { x[i] = change == 3 ? rand() % 1000 : value; want += x[i]; }      // 3: rand() % 1000, as in the test on the page
      CHECK(cudaMemcpy(cx, x, n * sizeof(float), cudaMemcpyHostToDevice));
    }
    CHECK(cudaMemset(total, 0, sizeof(float)));
    if (which == 0) sum_race<<<(n + 255) / 256, 256>>>(cx, total, n);
    if (which == 1) sum_no_barrier<<<(n + 255) / 256, 256>>>(cx, total, n);
    if (which == 2) sum<<<(n + 255) / 256, 256>>>(cx, total, n);
    CHECK(cudaGetLastError());
    CHECK(cudaMemcpy(&v, total, sizeof(float), cudaMemcpyDeviceToHost));
    if (v == want) right++;
    if (r < 20) printf(" %g", v);
  }
  printf(" | right %d of %d\n", right, launches);
}
