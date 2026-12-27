// Lesson 9: how many threads should be on the card at once? The same work (2^28 numbers squared) in different launch shapes.
// counters: smsp__average_warps_active_per_issue_active.ratio,smsp__issue_active.avg,sm__cycles_elapsed.max
#include "../kit.h"

// every thread takes one number and ends: the usual kernel
__global__ void one_each(const float* x, float* y, int n) { int i = blockIdx.x * blockDim.x + threadIdx.x; if (i < n) y[i] = x[i] * x[i]; }
// every thread takes a number, then the one `threads` places on, until the numbers are used up: so the launch decides how many threads share the work
__global__ void many_each(const float* x, float* y, int n) {
  int threads = gridDim.x * blockDim.x;
  for (long i = blockIdx.x * blockDim.x + threadIdx.x; i < n; i += threads) y[i] = x[i] * x[i];
}

int main() {
  const int n = 1 << 28; auto h = numbers(n); float *x = to_card(h), *y = on_card<float>(n); std::vector<float> want(1 << 20); char s[80];
  for (size_t i = 0; i < want.size(); i++) want[i] = h[i] * h[i];
  cudaDeviceProp p; CHECK(cudaGetDeviceProperties(&p, 0)); const int sms = p.multiProcessorCount;
  printf("the card: %d SMs, each holds at most %d threads (%d warps), %d registers of 4 bytes, so %d per thread when full; a thread block has at most %d threads\n",
         sms, p.maxThreadsPerMultiProcessor, p.maxThreadsPerMultiProcessor / 32, p.regsPerMultiprocessor, p.regsPerMultiprocessor / p.maxThreadsPerMultiProcessor, p.maxThreadsPerBlock);
  printf("one thread block per SM (%d), more and more warps in it\n", sms);
  for (int t : {32, 64, 128, 256, 512, 1024}) {
    auto go = [&] { many_each<<<sms, t>>>(x, y, n); };
    CHECK(cudaMemset(y, 0, 4L * n)); go(); LAUNCHED(); double d = largest_difference(to_host(y, 1 << 20), want); if (d) printf("WRONG %g\n", d);
    snprintf(s, 80, "%d blocks of %d: %d warp%s per SM", sms, t, t / 32, t == 32 ? "" : "s"); report(s, card_ms(go), 8.0 * n, n);
  }
  printf("one number per thread, five sizes of the thread block\n");
  for (int t : {4, 16, 32, 256, 1024}) {
    auto go = [&] { one_each<<<n / t, t>>>(x, y, n); };
    snprintf(s, 80, "%d blocks of %d", n / t, t); report(s, card_ms(go), 8.0 * n, n);
  }
}
