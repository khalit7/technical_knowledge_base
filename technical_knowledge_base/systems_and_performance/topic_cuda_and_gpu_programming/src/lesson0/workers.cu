// One worker against one worker, then all of them: a chain of 100,000 rounds, v = v * a + b, each round needs the result of the one before.
// The card's own answer says how many threads it can hold at the same time.
#include "../world/kit.h"
#include <thread>
__global__ void chain(float* out, float a, float b, int rounds) {
  float v = blockIdx.x * blockDim.x + threadIdx.x;
  for (int r = 0; r < rounds; r++) v = v * a + b;
  if (v == 12345.678f) *out = v;                       // never true; the compiler does not know that and must calculate v
}
__attribute__((noinline)) float chain_cpu(float v, float a, float b, int rounds) { for (int r = 0; r < rounds; r++) v = v * a + b; return v; }
int main() {
  cudaDeviceProp p; CHECK(cudaGetDeviceProperties(&p, 0)); int per, sm = p.multiProcessorCount; CHECK(cudaDeviceGetAttribute(&per, cudaDevAttrMaxThreadsPerMultiProcessor, 0));
  int all = sm * per; printf("the card: %d SMs x %d threads = %d threads at the same time; the processor: %u threads of its system on %u cores\n", sm, per, all, std::thread::hardware_concurrency(), std::thread::hardware_concurrency() / 2);
  const int rounds = 100000; float *out = on_card<float>(1); volatile float a = 0.5f, b = 1; volatile float sink;
  printf("one core, one chain: %.1f us\n", host_ms([&] { sink = chain_cpu(3, a, b, rounds); }, 41) * 1e3);
  printf("card, 1 thread, one chain: %.1f us\n", card_ms([&] { chain<<<1, 1>>>(out, a, b, rounds); }) * 1e3);
  printf("card, %d threads, one chain each: %.1f us\n", all, card_ms([&] { chain<<<all / 256, 256>>>(out, a, b, rounds); }) * 1e3);
}
