// The times of sections 2 and 6 (medians of 21 launches between two events, kit.h). The last part, 134,217,728 losses, is the closed box of section 6.
#include "../../../src/world/kit.h"
__global__ void add_atomic(const float* loss, float* sum, int n) { int i = blockIdx.x * blockDim.x + threadIdx.x; if (i < n) atomicAdd(&sum[0], loss[i]); }
__global__ void add_places(const float* loss, float* sum, int n, int places) { int i = blockIdx.x * blockDim.x + threadIdx.x; if (i < n) atomicAdd(&sum[i % places], loss[i]); }
__global__ void add_shared(const float* loss, float* sum, int n) {
  __shared__ float s[256]; int t = threadIdx.x, i = blockIdx.x * blockDim.x + t; s[t] = i < n ? loss[i] : 0;
  for (int half = 128; half > 0; half /= 2) { __syncthreads(); if (t < half) s[t] += s[t + half]; }
  if (t == 0) atomicAdd(&sum[0], s[0]);
}
// the same with thread blocks of 1,024 threads: a quarter of the atomic additions
__global__ void add_shared_1024(const float* loss, float* sum, int n) {
  __shared__ float s[1024]; int t = threadIdx.x, i = blockIdx.x * blockDim.x + t; s[t] = i < n ? loss[i] : 0;
  for (int half = 512; half > 0; half /= 2) { __syncthreads(); if (t < half) s[t] += s[t + half]; }
  if (t == 0) atomicAdd(&sum[0], s[0]);
}
// the same as add_shared, but each thread block adds to one of 64 places
__global__ void add_shared_64(const float* loss, float* sum, int n) {
  __shared__ float s[256]; int t = threadIdx.x, i = blockIdx.x * blockDim.x + t; s[t] = i < n ? loss[i] : 0;
  for (int half = 128; half > 0; half /= 2) { __syncthreads(); if (t < half) s[t] += s[t + half]; }
  if (t == 0) atomicAdd(&sum[blockIdx.x % 64], s[0]);
}
__global__ void empty(const float* loss, float* sum, int n) { }
int main() {
  const int n = 1 << 20, big = 1 << 27; std::vector<float> loss(big); double right = 0, all = 0;
  for (int i = 0; i < big; i++) { loss[i] = i * 7LL % 23 * 0.25f; if (i < n) right += loss[i]; all += loss[i]; }
  float *x = to_card(loss), *s = on_card<float>(n);
  auto one = [&](const char* w, double want, auto launch) { CHECK(cudaMemset(s, 0, 4)); launch(); LAUNCHED(); printf("answer | %s | %.2f | right %.2f\n", w, to_host(s, 1)[0], want); };
  one("one atomic addition per loss", right, [&] { add_atomic<<<n / 256, 256>>>(x, s, n); });
  one("halving, one per thread block", right, [&] { add_shared<<<n / 256, 256>>>(x, s, n); });
  report("one atomic addition per loss", card_ms([&] { add_atomic<<<n / 256, 256>>>(x, s, n); }), 4.0 * n, n);
  report("halving, one per thread block", card_ms([&] { add_shared<<<n / 256, 256>>>(x, s, n); }), 4.0 * n, n);
  report_plain("empty kernel, 4,096 thread blocks", card_ms([&] { empty<<<n / 256, 256>>>(x, s, n); }));
  for (int k : {1, 2, 8, 256, 4096, n}) { CHECK(cudaMemset(s, 0, 4 * n)); add_places<<<n / 256, 256>>>(x, s, n, k); LAUNCHED(); auto v = to_host(s, k); double q = 0; for (float a : v) q += a; char w[64]; snprintf(w, 64, "%d places", k); if (q != right) printf("WRONG "); report(w, card_ms([&] { add_places<<<n / 256, 256>>>(x, s, n, k); }), 4.0 * n, n); }
  one("134,217,728 losses, atomic", all, [&] { add_atomic<<<big / 256, 256>>>(x, s, big); });
  one("134,217,728 losses, halving", all, [&] { add_shared<<<big / 256, 256>>>(x, s, big); });
  report("134,217,728 losses, halving", card_ms([&] { add_shared<<<big / 256, 256>>>(x, s, big); }), 4.0 * big, big);
  one("134,217,728 losses, blocks of 1,024", all, [&] { add_shared_1024<<<big / 1024, 1024>>>(x, s, big); });
  report("134,217,728 losses, blocks of 1,024", card_ms([&] { add_shared_1024<<<big / 1024, 1024>>>(x, s, big); }), 4.0 * big, big);
  report("134,217,728 losses, halving, 64 places", card_ms([&] { add_shared_64<<<big / 256, 256>>>(x, s, big); }), 4.0 * big, big);
  report("134,217,728 losses, atomic", card_ms([&] { add_atomic<<<big / 256, 256>>>(x, s, big); }, 21), 4.0 * big, big);
  LAUNCHED();
}
