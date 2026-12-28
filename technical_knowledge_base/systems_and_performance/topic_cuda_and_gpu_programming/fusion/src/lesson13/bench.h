// lesson 13: shared by the measuring programs. The kernels are those of fusion.cu (its main is renamed away)
#pragma once
#define main page_main
#include "fusion.cu"
#undef main
#include <algorithm>
#include <chrono>
#include <functional>
#include <vector>
using Launch = std::function<void()>;
inline bool counting() { return getenv("KIT_ONCE"); }          // for the profiler: one launch each
// events: 100 launches (at least; at most half a second) to warm up, the middle of 21
inline float events(const Launch& go) {
  if (counting()) { go(); CHECK(cudaGetLastError()); CHECK(cudaDeviceSynchronize()); return 0; }
  auto t0 = std::chrono::steady_clock::now(); for (int k = 0; k < 100 && std::chrono::steady_clock::now() - t0 < std::chrono::milliseconds(500); k++) { go(); CHECK(cudaDeviceSynchronize()); }
  CHECK(cudaGetLastError()); cudaEvent_t a, b; CHECK(cudaEventCreate(&a)); CHECK(cudaEventCreate(&b)); std::vector<float> t;
  for (int k = 0; k < 21; k++) { float ms; CHECK(cudaEventRecord(a)); go(); CHECK(cudaEventRecord(b)); CHECK(cudaEventSynchronize(b)); CHECK(cudaEventElapsedTime(&ms, a, b)); t.push_back(ms * 1000); }
  CHECK(cudaGetLastError()); cudaEventDestroy(a); cudaEventDestroy(b); std::sort(t.begin(), t.end()); return t[10];
}
// the stopwatch with a wait before each look: the middle of `times` launches
inline double stopwatch(const Launch& go, int times = 501) {
  std::vector<double> t; for (int k = 0; k < times + 100; k++) { CHECK(cudaDeviceSynchronize()); auto a = std::chrono::steady_clock::now(); go(); CHECK(cudaDeviceSynchronize()); auto b = std::chrono::steady_clock::now(); if (k >= 100) t.push_back(std::chrono::duration<double, std::micro>(b - a).count()); }
  CHECK(cudaGetLastError()); std::sort(t.begin(), t.end()); return t[times / 2];
}
inline float* card(size_t n) { float* p; CHECK(cudaMalloc(&p, n * 4)); return p; }
