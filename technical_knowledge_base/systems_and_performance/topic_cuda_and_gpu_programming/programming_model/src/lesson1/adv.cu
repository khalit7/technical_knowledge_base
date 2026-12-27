// Runs on the card behind the dated notes in the Advanced tab. ./adv: race, launch cost, thread block size, waves, index. ./adv <mode> <floats past the start>: 0 reads, 1 writes, 2 asserts.
#include <algorithm>
#include <cassert>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <cuda_runtime.h>
#include "../cuda/kernels/p1_index.cu"
#include "../cuda/kernels/p2_sync.cu"
#undef B
#define CK(x) do { cudaError_t e = (x); if (e) { printf("%d %s\n", __LINE__, cudaGetErrorName(e)); exit(1); } } while (0)
#define SHOW(x) do { cudaError_t e = (x); printf("  %-58s %d %s\n", #x, (int)e, cudaGetErrorName(e)); } while (0)
__global__ void rd(const float* x, float* y, long long off) { y[threadIdx.x] = x[off + threadIdx.x]; }
__global__ void wr(float* x, long long off) { x[off + threadIdx.x] = 7; }
__global__ void as(int n) { assert(threadIdx.x < n); }
__global__ void tiny(float* y) { y[blockIdx.x * blockDim.x + threadIdx.x] += 1; }
__global__ void nothing(int* y) { if (y == nullptr) return; y[0] = 1; }
__global__ void work(float* y, int it) { float a = threadIdx.x, b = 1.0001f; for (int k = 0; k < it; k++) { a = fmaf(a, b, .5f); b = fmaf(b, .9999f, .0001f); } y[blockIdx.x * blockDim.x + threadIdx.x] = a + b; }
double now() { return std::chrono::duration<double, std::micro>(std::chrono::steady_clock::now().time_since_epoch()).count(); }
double mid(std::vector<double> t) { std::sort(t.begin(), t.end()); return t[t.size() / 2]; }
template <class F> double med(F f) {   // two events on the card around the launch, 21 times after 5 to warm up
  cudaEvent_t a, b; cudaEventCreate(&a); cudaEventCreate(&b); std::vector<double> t;
  for (int i = 0; i < 26; i++) { cudaEventRecord(a); f(); cudaEventRecord(b); cudaEventSynchronize(b); float m; cudaEventElapsedTime(&m, a, b); if (i >= 5) t.push_back(m * 1000); }
  CK(cudaGetLastError()); return mid(t);
}
int errors(int mode, long long off) {
  int n = 1 << 20; float *x, *y, *z; cudaMalloc(&x, n * 4); cudaMalloc(&y, n * 4); std::vector<float> h(n);
  printf("mode %d, %lld floats past the start of an array of %d\n", mode, off, n);
  if (mode == 0) rd<<<1, 32>>>(x, y, off); if (mode == 1) wr<<<1, 32>>>(x, off); if (mode == 2) as<<<1, 32>>>(8);
  SHOW(cudaGetLastError()); cudaError_t e = cudaMemcpy(h.data(), y, n * 4, cudaMemcpyDeviceToHost); printf("  copy back: %d %s\n", (int)e, cudaGetErrorName(e));
  if (e) { SHOW(cudaGetLastError()); SHOW(cudaGetLastError()); SHOW(cudaMalloc(&z, 64)); SHOW(cudaFree(x)); SHOW(cudaDeviceSynchronize()); SHOW(cudaDeviceReset()); SHOW(cudaMalloc(&z, 64)); }
  return 0;
}
int main(int c, char** v) {
  if (c > 1) return errors(atoi(v[1]), atoll(v[2]));
  const int R = 65536, n = R * 256; std::vector<float> h(n), want(R), got(R); float *x, *y;
  for (int i = 0; i < n; i++) h[i] = (i * 7919u >> 3) % 10; for (int r = 0; r < R; r++) for (int i = 0; i < 256; i++) want[r] += h[r * 256 + i];
  CK(cudaMalloc(&x, n * 4)); CK(cudaMalloc(&y, n * 4)); CK(cudaMemcpy(x, h.data(), n * 4, cudaMemcpyHostToDevice));
  for (int racy = 0; racy < 2; racy++) { printf(racy ? "without the barrier, wrong of 65536:" : "with the barrier, wrong of 65536:"); for (int rep = 0; rep < 10; rep++) { if (racy) block_sum_racy<<<R, 256>>>(x, y); else block_sum<<<R, 256>>>(x, y); CK(cudaMemcpy(got.data(), y, R * 4, cudaMemcpyDeviceToHost)); int bad = 0; for (int r = 0; r < R; r++) bad += got[r] != want[r]; printf(" %d", bad); } puts(""); }
  std::vector<double> t, q; for (int i = 0; i < 1100; i++) { double a = now(); tiny<<<4, 256>>>(y); cudaDeviceSynchronize(); if (i >= 100) t.push_back(now() - a); } printf("launch and wait each time: %.2f us per kernel\n", mid(t)); t.clear();
  for (int k = 0; k < 21; k++) { double a = now(); for (int i = 0; i < 200; i++) tiny<<<4, 256>>>(y); cudaDeviceSynchronize(); t.push_back((now() - a) / 200); } printf("200 launches, then one wait: %.2f us per kernel\n", mid(t));
  const long long N = 1 << 28; float *a, *b; CK(cudaMalloc(&a, N * 4)); CK(cudaMalloc(&b, N * 4)); CK(cudaMemset(a, 0, N * 4));
  for (int B : {32, 64, 128, 256, 512, 1024}) printf("y = 2x, 2^28 floats, thread blocks of %d: %.0f us; an empty kernel with as many: %.0f us\n", B, med([&] { scale_1d<<<(int)(N / B), B>>>(a, b, 2.f, (int)N); }), med([&] { nothing<<<(int)(N / B), B>>>(nullptr); }));
  for (int T : {1024, 256}) { printf("only calculation, thread blocks of %d (how many: us)", T); for (int g : {1, 170, 171, 340, 341, 1020, 1021, 2040, 2041}) if (T == 256 || g < 1000) printf(" %d: %.0f", g, med([&] { work<<<g, T>>>(y, 20000); })); puts(""); }
  unsigned block = (1u << 23) + 5, dim = 256; int i = block * dim; printf("thread block 2^23 + 5 of 256, thread 0: int index %d, i < n: %d\n", i, i < 2147483647);
}
