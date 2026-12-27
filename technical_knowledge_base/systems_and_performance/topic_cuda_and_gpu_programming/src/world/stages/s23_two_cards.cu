// where: cards
// build: -I$CUDA_HOME/../nccl/include -L$CUDA_HOME/../nccl/lib -l:libnccl.so.2 -Xlinker -rpath=$CUDA_HOME/../nccl/lib -lpthread
// Lesson 23: the slopes of the small GPT (3,186,944 numbers) on two cards, added up by hand and by NCCL. The two cards here cannot read each other's memory: everything passes through the processor's.
#include "../kit.h"
#include <nccl.h>
#define NC(call) do { ncclResult_t e_ = (call); if (e_ != ncclSuccess) { printf("FAILED %s: %s\n", #call, ncclGetErrorString(e_)); exit(1); } } while (0)
__global__ void add(float* a, const float* b, int n) { int i = blockIdx.x * blockDim.x + threadIdx.x; if (i < n) a[i] += b[i]; }

int main() {
  int n = 3186944, there, back; CHECK(cudaDeviceCanAccessPeer(&there, 0, 1)); CHECK(cudaDeviceCanAccessPeer(&back, 1, 0)); printf("can card 0 read card 1's memory: %d, the other way: %d\n", there, back);
  std::vector<float> h[2] = {numbers(n, 1), numbers(n, 2)}, want(n); for (int i = 0; i < n; i++) want[i] = h[0][i] + h[1][i];
  float *mine[2], *other[2], *between[2]; cudaStream_t s[2];
  for (int r = 0; r < 2; r++) { CHECK(cudaSetDevice(r)); mine[r] = to_card(h[r]); other[r] = on_card<float>(n); CHECK(cudaStreamCreate(&s[r])); CHECK(cudaMallocHost(&between[r], 4L * n)); }
  auto fill = [&] { for (int r = 0; r < 2; r++) { CHECK(cudaSetDevice(r)); CHECK(cudaMemcpy(mine[r], h[r].data(), 4L * n, cudaMemcpyHostToDevice)); CHECK(cudaDeviceSynchronize()); } };
  auto wait = [&] { for (int r = 0; r < 2; r++) CHECK(cudaStreamSynchronize(s[r])); };
  // 1. simple: each card sends all its slopes to the other, both add
  auto whole = [&] {
    for (int r = 0; r < 2; r++) { CHECK(cudaSetDevice(r)); CHECK(cudaMemcpyAsync(between[r], mine[r], 4L * n, cudaMemcpyDeviceToHost, s[r])); } wait();
    for (int r = 0; r < 2; r++) { CHECK(cudaSetDevice(r)); CHECK(cudaMemcpyAsync(other[r], between[1 - r], 4L * n, cudaMemcpyHostToDevice, s[r])); add<<<(n + 255) / 256, 256, 0, s[r]>>>(mine[r], other[r], n); } wait();
  };
  // 2. halves: card r adds up only half r, then the finished halves are exchanged
  const int half = n / 2;
  auto halves = [&] {
    auto swap = [&](bool first) {
      for (int r = 0; r < 2; r++) { int part = first ? 1 - r : r; CHECK(cudaSetDevice(r)); CHECK(cudaMemcpyAsync(between[r], mine[r] + part * half, 4L * half, cudaMemcpyDeviceToHost, s[r])); } wait();
      for (int r = 0; r < 2; r++) { CHECK(cudaSetDevice(r)); if (first) { CHECK(cudaMemcpyAsync(other[r], between[1 - r], 4L * half, cudaMemcpyHostToDevice, s[r])); add<<<(half + 255) / 256, 256, 0, s[r]>>>(mine[r] + r * half, other[r], half); } else CHECK(cudaMemcpyAsync(mine[r] + (1 - r) * half, between[1 - r], 4L * half, cudaMemcpyHostToDevice, s[r])); } wait();
    }; swap(true); swap(false);
  };
  ncclComm_t c[2]; int cards[2] = {0, 1}; NC(ncclCommInitAll(c, 2, cards));
  auto nccl = [&] { NC(ncclGroupStart()); for (int r = 0; r < 2; r++) NC(ncclAllReduce(mine[r], mine[r], n, ncclFloat, ncclSum, c[r], s[r])); NC(ncclGroupEnd()); wait(); };
  auto check = [&](const char* name, auto f) { fill(); f(); for (int r = 0; r < 2; r++) { CHECK(cudaSetDevice(r)); char t[80]; snprintf(t, 80, "%s, card %d", name, r); answer(t, largest_difference(to_host(mine[r], n), want), "a loop"); } for (int k = 0; k < 20; k++) f(); report_plain(name, host_ms(f, 21)); };
  check("by hand, everything both ways", whole); check("by hand, halves", halves); check("NCCL all-reduce", nccl);
  printf("bytes that each card sends: %.0f for everything, %.0f for two halves\n", 4.0 * n, 2 * 4.0 * half);
}
