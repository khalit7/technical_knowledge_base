// Lesson 7: how long one read takes, and how much can be read per second, in shared memory, the L1 cache, the L2 cache and the card's memory.
#include "../kit.h"
// one thread follows a chain of places, 128 bytes or more apart: each read must end before the next can start
__global__ void chase(const int* next, long* cycles, int steps, int walk) {
  int p = 0; for (int k = 0; k < walk; k++) p = next[p];                    // a first walk over all of it, so that the caches hold what fits
  long t = clock64(); for (int k = 0; k < steps; k++) p = next[p];
  t = clock64() - t; cycles[0] = t; cycles[1] = p;
}
__global__ void chase_shared(long* cycles, int steps) {
  __shared__ int s[1024]; for (int k = 0; k < 1024; k++) s[k] = (k + 33) % 1024;
  int p = 0; long t = clock64(); for (int k = 0; k < steps; k++) p = s[p];
  t = clock64() - t; cycles[0] = t; cycles[1] = p;
}
// many threads read what is near: shared memory, or 16,384 bytes of an array that stay in the L1 cache. The order must not repeat with the unrolling (steps of 768, 5 at once):
// with steps of 256 and 16 at once nvcc read each number once and used it for many rounds, and the speeds came out six times too high (182 and 179; found 2026-12-27 with the count of reads)
__global__ void read_shared(float* never, int rounds) {
  __shared__ float s[4096]; int t = threadIdx.x; for (int k = t; k < 4096; k += 256) s[k] = k; __syncthreads(); float a = 0;
  #pragma unroll 5
  for (int r = 0; r < rounds; r++) a += s[(t + r * 768) & 4095];
  if (a == 1.5f) *never = a;
}
__global__ void read_l1(const float* x, float* never, int rounds) {
  int t = threadIdx.x; float a = 0;
  #pragma unroll 5
  for (int r = 0; r < rounds; r++) a += x[(t + r * 768) & 4095];
  if (a == 1.5f) *never = a;
}
long chain(size_t bytes, long* cycles, int steps) {                         // places 128 bytes apart in a mixed order
  int n = bytes / 128; std::vector<int> order(n), next((size_t)n * 32); for (int i = 0; i < n; i++) order[i] = i; std::mt19937 g(3); std::shuffle(order.begin(), order.end(), g);
  for (int i = 0; i < n; i++) next[order[i] * 32] = order[(i + 1) % n] * 32;
  int* c = to_card(next); chase<<<1, 1>>>(c, cycles, steps, n); LAUNCHED(); long r = to_host(cycles, 1)[0]; chase<<<1, 1>>>(c, cycles, steps, std::min(n, 400000)); r = std::min(r, to_host(cycles, 1)[0]); cudaFree(c); return r;
}
int main() {
  cudaDeviceProp p; CHECK(cudaGetDeviceProperties(&p, 0));
  printf("the card says: %d SMs, %d threads and %d registers of 4 bytes per SM, %zu bytes of shared memory per SM, %zu per thread block at most, L2 cache %d bytes, device memory %zu bytes\n", p.multiProcessorCount, p.maxThreadsPerMultiProcessor, p.regsPerMultiprocessor, p.sharedMemPerMultiprocessor, p.sharedMemPerBlockOptin, p.l2CacheSize, p.totalGlobalMem);
  long* cycles = on_card<long>(2); const int steps = 2048;
  chase_shared<<<1, 1>>>(cycles, steps); LAUNCHED(); printf("limit | one read, shared memory | %.0f cycles\n", to_host(cycles, 1)[0] / (double)steps);
  for (long kb : {32, 64, 96, 128, 160, 192, 256, 1024, 8192, 65536, 98304, 131072, 262144, 1048576})
    printf("limit | one read, walking over %ld bytes | %.0f cycles\n", kb * 1024, chain(kb * 1024, cycles, steps) / (double)steps);
  float *x = on_card<float>(4096), *never = on_card<float>(1); CHECK(cudaMemset(x, 0, 16384)); const int rounds = 1 << 14; const double bytes = 170.0 * 6 * 256 * rounds * 4;
  double a = card_ms([&] { read_shared<<<170 * 6, 256>>>(never, rounds); }), b = card_ms([&] { read_l1<<<170 * 6, 256>>>(x, never, rounds); });
  if (a > 0) printf("limit | shared memory, all 170 SMs | %.1f thousand GB per second\nlimit | L1 cache, all 170 SMs | %.1f thousand GB per second\n", bytes / a / 1e9, bytes / b / 1e9);
}
