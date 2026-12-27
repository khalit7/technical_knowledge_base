// Lesson 4: the sum by halving without its barrier. Wrong with 256 threads, and also with the 32 threads of a single warp.
#include "../kit.h"
template <int T, bool BARRIER> __global__ void block_sum(const float* x, float* out) {
  __shared__ float s[T]; int t = threadIdx.x; s[t] = x[blockIdx.x * T + t];
  for (int half = T / 2; half > 0; half /= 2) { if (BARRIER) __syncthreads(); if (t < half) s[t] += s[t + half]; }       // WRONG on purpose where BARRIER is false
  if (t == 0) out[blockIdx.x] = s[0];
}
int wrong(const float* out, int blocks, int want) { LAUNCHED(); int w = 0; for (float v : to_host(out, blocks)) w += v != want; return w; }
int main() {
  const int blocks = 10000; float *x = to_card(std::vector<float>(blocks * 256, 1)), *out = on_card<float>(blocks);
  for (int r = 0; r < 3; r++) {
    block_sum<32, false><<<blocks, 32>>>(x, out); int a = wrong(out, blocks, 32); block_sum<256, false><<<blocks, 256>>>(x, out); int b = wrong(out, blocks, 256); block_sum<256, true><<<blocks, 256>>>(x, out); int c = wrong(out, blocks, 256);
    printf("wrong sums of %d: 32 threads, no barrier %d; 256 threads, no barrier %d; 256 threads with barrier %d\n", blocks, a, b, c);
  }
}
