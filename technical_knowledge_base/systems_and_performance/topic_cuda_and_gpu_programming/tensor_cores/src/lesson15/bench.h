// lesson 15: shared by the measuring programs. The kernels are those of matmul_tensor.cu, the page's program (its main is renamed away).
#pragma once
#define main page_main
#include "matmul_tensor.cu"
#undef main
#include <functional>
#include <random>
#include <vector>
using Launch = std::function<void()>;
inline bool once() { return getenv("ONCE"); }                  // for the profiler: one launch each
// microseconds: the middle of 21 launches between two events, after 20 (small ones: 200) to warm up
inline double middle(const Launch& go) {
  if (once()) { go(); CHECK(cudaGetLastError()); CHECK(cudaDeviceSynchronize()); return 0; }
  static cudaEvent_t a, b; if (!a) { CHECK(cudaEventCreate(&a)); CHECK(cudaEventCreate(&b)); }
  std::vector<float> t; int warm = 20;
  for (int k = 0; k < warm + 21; k++) { float ms; CHECK(cudaEventRecord(a)); go(); CHECK(cudaEventRecord(b)); CHECK(cudaEventSynchronize(b)); CHECK(cudaEventElapsedTime(&ms, a, b)); if (k == 0 && ms < 1) warm = 200; if (k >= warm) t.push_back(ms); }
  CHECK(cudaGetLastError()); std::sort(t.begin(), t.end()); return t[10] * 1000;
}
// random numbers from -1 to 1, rounded to the type T (as many different ones as T has there)
template <class N> N* randoms(size_t n, unsigned seed) {
  std::mt19937 g(seed); std::vector<N> v(n); for (N& x : v) x = N(-1 + 2 * (g() / 4294967296.0f));
  N* p; CHECK(cudaMalloc(&p, n * sizeof(N))); CHECK(cudaMemcpy(p, v.data(), n * sizeof(N), cudaMemcpyHostToDevice)); return p;
}
template <class N> N* room(size_t n) { N* p; CHECK(cudaMalloc(&p, n * sizeof(N))); return p; }
template <class N> std::vector<N> back(const N* p, size_t n) { std::vector<N> v(n); CHECK(cudaMemcpy(v.data(), p, n * sizeof(N), cudaMemcpyDeviceToHost)); return v; }
inline double most(const std::vector<float>& a, const std::vector<float>& b) { double d = 0; for (size_t i = 0; i < a.size(); i++) { double e = std::fabs((double)a[i] - b[i]); if (!(e <= d)) d = std::isnan(e) ? INFINITY : e; } return d; }
inline void cublas(cublasHandle_t h, const bf16* A, const bf16* B, float* C, int R, int K, int N) { float one = 1, zero = 0; BLAS(cublasGemmEx(h, CUBLAS_OP_N, CUBLAS_OP_N, N, R, K, &one, B, CUDA_R_16BF, N, A, CUDA_R_16BF, K, &zero, C, CUDA_R_32F, N, CUBLAS_COMPUTE_32F, CUBLAS_GEMM_DEFAULT_TENSOR_OP)); }
