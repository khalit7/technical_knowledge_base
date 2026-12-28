// How long does the L1 cache need for one read of a warp, when its 32 numbers lie in 1, 2, 4, 8, 16 or 32 lines of 128 bytes? Everything is in the cache before the clock starts.
// One thread block of 1,024 threads (32 warps) alone on the card. Prints: ticks | lines, how far apart | 0 | ticks per read of a warp (the middle of 21 launches)
// Each round reads another of 8 groups of lines, in an order that does not repeat with the unrolling: so the compiler cannot carry out a read once for many rounds. The profiler's count of reads confirms it.
#include "../../../src/world/kit.h"
__global__ void read_lines(const float* x, long* ticks, float* never, int lines, int apart, int spread, int rounds) {
  int lane = threadIdx.x % 32, per = 32 / lines, at = lane / per * apart + lane % per * spread; float s = 0;   // spread 1: the numbers of a line are neighbours; more: they lie over all its pieces
  for (int k = 0; k < 8; k++) s += x[at + k * 32];
  __syncthreads();
  long start = clock64();
  #pragma unroll 5
  for (int k = 0; k < rounds; k++) s += x[at + (k * 3 & 7) * 32];
  if (s == 7.5f) never[lane] = s;
  __syncthreads();
  if (threadIdx.x == 0) ticks[0] = clock64() - start;
}
int main() {
  float *x = on_card<float>(1 << 22), *never = on_card<float>(32); long* ticks = on_card<long>(1); CHECK(cudaMemset(x, 0, 16 << 20)); const int rounds = 1000;
  for (int apart : {256, 1056, 16000}) for (int lines : {1, 2, 4, 8, 16, 32}) {
    std::vector<double> t; for (int r = 0; r < (getenv("KIT_ONCE") ? 1 : 31); r++) { read_lines<<<1, 1024>>>(x, ticks, never, lines, apart, 1, rounds); LAUNCHED(); double v = to_host(ticks, 1)[0] / (32.0 * rounds); if (r >= 10) t.push_back(v); }
    printf("ticks | %d lines, %d numbers apart | 0 | %.2f\n", lines, apart, t.empty() ? 0. : median(t));
  }
  // the pieces held at 32, only the lines change: lanes 8, 16 or 32 numbers apart
  for (int lines : {8, 16, 32}) {
    std::vector<double> t; for (int r = 0; r < (getenv("KIT_ONCE") ? 1 : 31); r++) { read_lines<<<1, 1024>>>(x, ticks, never, lines, 256, 8, rounds); LAUNCHED(); double v = to_host(ticks, 1)[0] / (32.0 * rounds); if (r >= 10) t.push_back(v); }
    printf("ticks | 32 pieces in %d lines | 0 | %.2f\n", lines, t.empty() ? 0. : median(t));
  }
}
