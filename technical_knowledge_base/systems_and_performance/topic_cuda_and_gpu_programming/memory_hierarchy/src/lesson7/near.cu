// How many bytes per second do shared memory and the L1 cache deliver, all 170 SMs together, when every thread reads one number at a time? Prints thousand GB per second.
// The world's s07_memory_levels.cu says 182 and 179: too much. There the offsets repeat with the unrolling, and the compiler reads each number once for many rounds: 87,040 reads reach the L1 cache instead of 44,564,480.
// Here the order does not repeat with the unrolling; the profiler's count of reads (out/near.count.txt) shows that every read is carried out.
#include "../../../src/world/kit.h"
__global__ void near_shared(float* never, int rounds) {
  __shared__ float s[4096]; int t = threadIdx.x; for (int k = t; k < 4096; k += 256) s[k] = k; __syncthreads(); float a = 0;
  #pragma unroll 5
  for (int r = 0; r < rounds; r++) a += s[(t + r * 768) & 4095];
  if (a == 1.5f) *never = a;
}
__global__ void near_l1(const float* x, float* never, int rounds) {
  int t = threadIdx.x; float a = 0;
  #pragma unroll 5
  for (int r = 0; r < rounds; r++) a += x[(t + r * 768) & 4095];
  if (a == 1.5f) *never = a;
}
int main() {
  float *x = on_card<float>(4096), *never = on_card<float>(1); CHECK(cudaMemset(x, 0, 16384)); const int rounds = 1 << 14;
  for (int per : {4, 6}) { const double bytes = 170.0 * per * 256 * rounds * 4;
    double a = card_ms([&] { near_shared<<<170 * per, 256>>>(never, rounds); }), b = card_ms([&] { near_l1<<<170 * per, 256>>>(x, never, rounds); });
    printf("near | shared memory, %d thread blocks per SM | 0 | %.2f\nnear | L1 cache, %d thread blocks per SM | 0 | %.2f\n", per, a > 0 ? bytes / a / 1e9 : 0, per, b > 0 ? bytes / b / 1e9 : 0); }
}
