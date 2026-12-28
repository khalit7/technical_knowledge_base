// Test bench of lesson 14 (not shown on the page): random matrices, the time of a launch, the check against cuBLAS.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <functional>
#include <random>
#include <vector>
#include <cublas_v2.h>
#include <cuda_runtime.h>
#define CHECK(call) if (cudaError_t e_ = (call)) { printf("%s: %s\n", #call, cudaGetErrorString(e_)); exit(1); }
#define BLAS(call) if (cublasStatus_t s_ = (call)) { printf("%s: %s\n", #call, cublasGetStatusString(s_)); exit(1); }
inline float* randoms(size_t n, unsigned seed) {              // between -1 and 1
  std::mt19937 g(seed); std::vector<float> v(n); for (float& x : v) x = -1 + 2 * (g() / 4294967296.0f);
  float* p; CHECK(cudaMalloc(&p, n * 4)); CHECK(cudaMemcpy(p, v.data(), n * 4, cudaMemcpyHostToDevice)); return p;
}
inline float* room(size_t n) { float* p; CHECK(cudaMalloc(&p, n * 4)); return p; }
inline std::vector<float> back(const float* p, size_t n) { std::vector<float> v(n); CHECK(cudaMemcpy(v.data(), p, n * 4, cudaMemcpyDeviceToHost)); return v; }
inline double most(const std::vector<float>& a, const std::vector<float>& b) { double d = 0; for (size_t i = 0; i < a.size(); i++) { double e = std::fabs((double)a[i] - b[i]); if (!(e <= d)) d = std::isnan(e) ? INFINITY : e; } return d; }
// microseconds: the middle of 21 launches between two events, after 20 (small ones: 200) to warm up; ONCE=1: one launch, for the profiler
inline double middle(const std::function<void()>& go) {
  if (getenv("ONCE")) { go(); CHECK(cudaGetLastError()); CHECK(cudaDeviceSynchronize()); return 0; }
  static cudaEvent_t a, b; if (!a) { CHECK(cudaEventCreate(&a)); CHECK(cudaEventCreate(&b)); }
  std::vector<float> t; int warm = 20;
  for (int k = 0; k < warm + 21; k++) { float ms; CHECK(cudaEventRecord(a)); go(); CHECK(cudaEventRecord(b)); CHECK(cudaEventSynchronize(b)); CHECK(cudaEventElapsedTime(&ms, a, b)); if (k == 0 && ms < 1) warm = 200; if (k >= warm) t.push_back(ms); }
  CHECK(cudaGetLastError()); std::sort(t.begin(), t.end()); return t[10] * 1000;
}
