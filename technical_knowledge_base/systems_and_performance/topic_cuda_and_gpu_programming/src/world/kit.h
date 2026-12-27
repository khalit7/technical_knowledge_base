// kit.h: the few helpers that every stage of the CUDA course uses. Nothing here is needed to understand a kernel.
#pragma once
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <random>
#include <vector>
#include <cuda_runtime.h>

// The card's limits, measured by stages/s06_limits.cu on card 0 (RTX 5090, 32 bit): bytes from device memory, bytes from the L2 cache, and calculations, per second.
// Arrays that together stay under 88 million bytes fit into the L2 cache, so after the first launch their bytes come from there.
// One calculation is one multiplication or one addition; a multiply-and-add counts as two.
constexpr double MEMORY = 1.70e12, L2 = 7.0e12, L2_HOLDS = 88e6, CALCULATIONS = 121e12;

// Stop with a readable message when a call of CUDA fails. After a launch write LAUNCHED(): a launch returns nothing, its error waits to be asked for.
#define CHECK(call) do { cudaError_t e_ = (call); if (e_ != cudaSuccess) { printf("FAILED %s: %s\n", #call, cudaGetErrorString(e_)); exit(1); } } while (0)
#define LAUNCHED() CHECK(cudaGetLastError())

// n random numbers from low to high; the same ones for the same seed
inline std::vector<float> numbers(size_t n, unsigned seed = 1, float low = -1, float high = 1) {
  std::mt19937 g(seed); std::vector<float> v(n);
  for (auto& x : v) x = low + (high - low) * (g() / 4294967296.0f);
  return v;
}
// memory on the card for n elements
template <class T> T* on_card(size_t n) { T* p; CHECK(cudaMalloc(&p, n * sizeof(T))); return p; }
// copy to the card, copy back
template <class T> T* to_card(const std::vector<T>& v) { T* p = on_card<T>(v.size()); CHECK(cudaMemcpy(p, v.data(), v.size() * sizeof(T), cudaMemcpyHostToDevice)); return p; }
template <class T> std::vector<T> to_host(const T* p, size_t n) { std::vector<T> v(n); CHECK(cudaMemcpy(v.data(), p, n * sizeof(T), cudaMemcpyDeviceToHost)); return v; }

// the largest difference between a result and its reference; a number that is not a number counts as infinitely wrong
template <class A, class B> double largest_difference(const std::vector<A>& a, const std::vector<B>& b) {
  if (a.size() != b.size()) return INFINITY;
  double d = 0; for (size_t i = 0; i < a.size(); i++) { double e = std::fabs((double)a[i] - (double)b[i]); if (!(e <= d)) d = std::isnan(e) ? INFINITY : e; }
  return d;
}
inline double median(std::vector<double> v) { std::sort(v.begin(), v.end()); size_t n = v.size(); return n % 2 ? v[n / 2] : (v[n / 2 - 1] + v[n / 2]) / 2; }

// Milliseconds of one launch on the card: the median of 21, each between two events, after 0.2 s of warming up.
// With KIT_ONCE=1 in the environment it launches once and returns 0: for the profiler and the memory checker.
template <class F> double card_ms(F launch, int repeats = 21) {
  if (getenv("KIT_ONCE")) { launch(); LAUNCHED(); CHECK(cudaDeviceSynchronize()); return 0; }
  auto t0 = std::chrono::steady_clock::now();
  do { launch(); CHECK(cudaDeviceSynchronize()); } while (std::chrono::steady_clock::now() - t0 < std::chrono::milliseconds(200));
  LAUNCHED();
  cudaEvent_t a, b; CHECK(cudaEventCreate(&a)); CHECK(cudaEventCreate(&b));
  std::vector<double> t;
  for (int r = 0; r < repeats; r++) {
    float ms; CHECK(cudaEventRecord(a)); launch(); CHECK(cudaEventRecord(b)); CHECK(cudaEventSynchronize(b)); CHECK(cudaEventElapsedTime(&ms, a, b)); t.push_back(ms);
  }
  LAUNCHED(); cudaEventDestroy(a); cudaEventDestroy(b);
  return median(t);
}
// Milliseconds of a piece of work on the processor: the median of a few runs.
template <class F> double host_ms(F work, int repeats = 5) {
  std::vector<double> t;
  for (int r = 0; r < repeats; r++) { auto a = std::chrono::steady_clock::now(); work(); t.push_back(std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - a).count()); }
  return median(t);
}

// One line per measured kernel: its time, the shortest time that the limits allow, and the share of the limit it reaches.
// bytes: what must be read and written at least once, that is, the sizes of its arrays. calculations: multiplications plus additions.
// peak: calculations per second, when it is not the limit of the 32-bit lanes (tensor cores: lesson 15).
// SIZE stands behind every name when one program runs its kernels at several sizes: snprintf(SIZE, 64, ", %d rows", rows)
inline char SIZE[64] = "";
inline const char* with_size(const char* name) { static char s[160]; snprintf(s, 160, "%s%s", name, SIZE); return s; }
inline void report(const char* name, double ms, double bytes, double calculations, double peak = CALCULATIONS) {
  bool l2 = bytes < L2_HOLDS; double m = bytes / (l2 ? L2 : MEMORY) * 1e3, c = calculations / peak * 1e3, best = std::max(m, c);
  if (ms <= 0) return;
  printf("time | %-46s | %10.2f µs | limit %8.2f µs (%s) | %5.1f %%\n", with_size(name), ms * 1e3, best * 1e3, m >= c ? (l2 ? "bytes, L2" : "bytes") : "calculations", 100 * best / ms);
}
// the same line for a piece of work without a limit
inline void report_plain(const char* name, double ms) { if (ms > 0) printf("time | %-46s | %10.2f µs\n", with_size(name), ms * 1e3); }
inline void answer(const char* name, double difference, const char* against) { printf("answer | %s | largest difference %.3g | against %s\n", with_size(name), difference, against); }
