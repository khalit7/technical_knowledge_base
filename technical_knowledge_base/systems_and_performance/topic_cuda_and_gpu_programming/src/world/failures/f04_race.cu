// Lesson 4: a race that everybody sees, and one that hides: with one thread block the wrong kernel is right.
#include "../kit.h"
// WRONG on purpose. Every thread block adds its own sum to the total with an ordinary addition; one lane speaks for its block.
__global__ void sum(const float* x, float* total, int n) {
  __shared__ float s[256]; int t = threadIdx.x, i = blockIdx.x * 256 + t; s[t] = i < n ? x[i] : 0;
  for (int half = 128; half > 0; half /= 2) { __syncthreads(); if (t < half) s[t] += s[t + half]; }
  if (t == 0) *total = *total + s[0];
}
int main() {
  float* total = on_card<float>(1);
  for (int n : {200, 256, 512, 2560, 1000000}) {
    std::vector<float> ones(n, 1); float* x = to_card(ones); int right = 0; printf("%7d ones, %4d thread blocks, ten launches:", n, (n + 255) / 256);
    for (int r = 0; r < 10; r++) { CHECK(cudaMemset(total, 0, 4)); sum<<<(n + 255) / 256, 256>>>(x, total, n); LAUNCHED(); float v = to_host(total, 1)[0]; right += v == n; printf(" %.0f", v); }
    printf("   right: %d of 10\n", right); cudaFree(x);
  }
}
