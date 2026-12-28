// How fast does the card tick while a kernel runs again and again for 2 seconds? The driver's own readings (NVML), the last 1.5 s of each.
// Four kernels: multiply and add only, 32 bits; the same with two 16-bit numbers in each lane; our fastest matmul; cuBLAS.
#include "bench.h"
#include <chrono>
extern "C" { typedef struct nvmlDevice* Dev; int nvmlInit_v2(); int nvmlDeviceGetHandleByPciBusId_v2(const char*, Dev*); int nvmlDeviceGetClockInfo(Dev, int, unsigned*); int nvmlDeviceGetPowerUsage(Dev, unsigned*); int nvmlDeviceGetCurrentClocksEventReasons(Dev, unsigned long long*); }
#include <cuda_fp16.h>
const int TURNS = 4096;
__global__ void only32(float* o) {                              // 8 chains of multiply-and-add in each lane, 16 x TURNS links each
  float v[8], m = 0.999f, p = 0.5f;
  #pragma unroll
  for (int j = 0; j < 8; j++) v[j] = threadIdx.x % 7 + j;
  for (int i = 0; i < TURNS; i++) {
    #pragma unroll
    for (int k = 0; k < 16; k++)
      #pragma unroll
      for (int j = 0; j < 8; j++) v[j] = v[j] * m + p; }
  float s = 0;
  #pragma unroll
  for (int j = 0; j < 8; j++) s += *(float*)&v[j];
  if (s == 12345.678f) o[threadIdx.x] = s;                    // keeps the work alive
}
__global__ void only16(float* o) {                              // the same, two 16-bit numbers in each lane
  __half2 v[8], m = __float2half2_rn(0.999f), p = __float2half2_rn(0.5f);
  #pragma unroll
  for (int j = 0; j < 8; j++) v[j] = __float2half2_rn((float)(threadIdx.x % 7 + j));
  for (int i = 0; i < TURNS; i++) {
    #pragma unroll
    for (int k = 0; k < 16; k++)
      #pragma unroll
      for (int j = 0; j < 8; j++) v[j] = __hfma2(v[j], m, p); }
  float s = 0;
  #pragma unroll
  for (int j = 0; j < 8; j++) s += *(float*)&v[j];
  if (s == 12345.678f) o[threadIdx.x] = s;
}
// lesson 9's kernel; F numbers are fetched by one read (1: as in lesson 9)
template <int P, int F> __global__ void patch(const float* A, const float* B, float* C, int rows, int inner, int cols) {
  const int T = 16 * P; __shared__ __align__(16) float a[32][T], b[32][T];
  int me = threadIdx.y * 16 + threadIdx.x, row = blockIdx.y * T, col = blockIdx.x * T, r = threadIdx.y * P, c = threadIdx.x * P; float sum[P][P] = {};
  for (int first = 0; first < inner; first += 32) {
    if (F == 1) for (int i = me; i < 32 * T; i += 256) {
      a[i % 32][i / 32] = A[(row + i / 32) * inner + first + i % 32];
      b[i / T][i % T] = B[(first + i / T) * cols + col + i % T]; }
    else for (int i = me * 4; i < 32 * T; i += 1024) {
      float4 p = *(const float4*)&A[(row + i / 32) * inner + first + i % 32];
      a[i % 32][i / 32] = p.x; a[i % 32 + 1][i / 32] = p.y; a[i % 32 + 2][i / 32] = p.z; a[i % 32 + 3][i / 32] = p.w;
      *(float4*)&b[i / T][i % T] = *(const float4*)&B[(first + i / T) * cols + col + i % T]; }
    __syncthreads();
    for (int k = 0; k < 32; k++) {
      #pragma unroll
      for (int i = 0; i < P; i++)
        #pragma unroll
        for (int j = 0; j < P; j++) sum[i][j] += a[k][r + i] * b[k][c + j]; }
    __syncthreads(); }
  for (int i = 0; i < P; i++) for (int j = 0; j < P; j++) C[(row + r + i) * cols + col + c + j] = sum[i][j];
}
int main() {
  const int n = 4096; float *A = randoms((size_t)n * n, 1), *B = randoms((size_t)n * n, 2), *C = room((size_t)n * n), one = 1, zero = 0; cublasHandle_t h; BLAS(cublasCreate(&h));
  char bus[32]; Dev d; CHECK(cudaDeviceGetPCIBusId(bus, 32, 0)); if (nvmlInit_v2() || nvmlDeviceGetHandleByPciBusId_v2(bus, &d)) return 1;
  auto loop = [&](const char* name, double work, std::function<void()> go) {
    std::vector<unsigned> f, w; std::vector<double> t; unsigned long long why = 0, r; auto now = [] { return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count(); }; double t0 = now(), a = t0, b;
    do { for (int k = 0; k < 20; k++) go(); CHECK(cudaDeviceSynchronize()); b = now(); if (b - t0 > 0.5) { unsigned x, y; for (int k = 0; k < 20; k++) go(); nvmlDeviceGetClockInfo(d, 1, &x); nvmlDeviceGetPowerUsage(d, &y); nvmlDeviceGetCurrentClocksEventReasons(d, &r); why |= r; CHECK(cudaDeviceSynchronize()); f.push_back(x); w.push_back(y / 1000); t.push_back((b - a) / 20 * 1e6); } a = now(); } while (b - t0 < 2);
    std::sort(f.begin(), f.end()); std::sort(w.begin(), w.end()); std::sort(t.begin(), t.end()); double us = t[t.size() / 2]; CHECK(cudaGetLastError());
    printf("%s | %u MHz (%u to %u) | %u W | power limit named by the driver: %s | %.0f us | %.1f million million calculations per second\n", name, f[f.size() / 2], f[0], f.back(), w[w.size() / 2], why & 4 ? "yes" : "no", us, work / us / 1e6); fflush(stdout); };
  const double lanes = 170.0 * 8 * 1024, links = 16.0 * TURNS * 8 * 2;
  loop("only 32 bits", lanes * links, [&] { only32<<<170 * 8, 1024>>>(C); });
  loop("only 16 bits", lanes * links * 2, [&] { only16<<<170 * 8, 1024>>>(C); });
  loop("ours", 2.0 * n * n * n, [&] { patch<8, 4><<<dim3(32, 32), dim3(16, 16)>>>(A, B, C, n, n, n); });
  loop("cuBLAS", 2.0 * n * n * n, [&] { BLAS(cublasSgemm(h, CUBLAS_OP_N, CUBLAS_OP_N, n, n, n, &one, B, n, A, n, &zero, C, n)); });
}
