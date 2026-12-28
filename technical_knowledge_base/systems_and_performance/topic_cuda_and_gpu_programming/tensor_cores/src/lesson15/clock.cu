// How fast does the card tick while a kernel runs again and again for 2 seconds? The driver's own readings (NVML), the last 1.5 s of each.
#include "bench.h"
#include <chrono>
extern "C" { typedef struct nvmlDevice* Dev; int nvmlInit_v2(); int nvmlDeviceGetHandleByPciBusId_v2(const char*, Dev*); int nvmlDeviceGetClockInfo(Dev, int, unsigned*); int nvmlDeviceGetPowerUsage(Dev, unsigned*); int nvmlDeviceGetCurrentClocksEventReasons(Dev, unsigned long long*); }
__global__ void only_products(float* never, unsigned a, unsigned b, int turns) {
  float c[8][4] = {}; unsigned x[4] = {a, a, a, a}, y[2] = {b, b};
  for (int r = 0; r < turns; r++)
    #pragma unroll
    for (int i = 0; i < 8; i++) tensor_core(c[i], x, y);
  float s = 0; for (int i = 0; i < 8; i++) for (int j = 0; j < 4; j++) s += c[i][j]; if (s == 12345.678f) *never = s;
}
int main() {
  const size_t N2 = (size_t)n * n; cA = randoms<bf16>(N2, 1); cB = randoms<bf16>(N2, 2); cC = room<float>(N2); BLAS(cublasCreate(&handle));
  char bus[32]; Dev d; CHECK(cudaDeviceGetPCIBusId(bus, 32, 0)); if (nvmlInit_v2() || nvmlDeviceGetHandleByPciBusId_v2(bus, &d)) return 1;
  auto loop = [&](const char* name, double work, Launch go) {
    std::vector<unsigned> f, w; std::vector<double> t; unsigned long long why = 0, r; auto now = [] { return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count(); }; double t0 = now(), a = t0, b;
    do { for (int k = 0; k < 20; k++) go(); CHECK(cudaDeviceSynchronize()); b = now(); if (b - t0 > 0.5) { unsigned x, y; for (int k = 0; k < 20; k++) go(); nvmlDeviceGetClockInfo(d, 1, &x); nvmlDeviceGetPowerUsage(d, &y); nvmlDeviceGetCurrentClocksEventReasons(d, &r); why |= r; CHECK(cudaDeviceSynchronize()); f.push_back(x); w.push_back(y / 1000); t.push_back((b - a) / 20 * 1e6); } a = now(); } while (b - t0 < 2);
    std::sort(f.begin(), f.end()); std::sort(w.begin(), w.end()); std::sort(t.begin(), t.end()); double us = t[t.size() / 2]; CHECK(cudaGetLastError());
    printf("%s | %u MHz (%u to %u) | %u W | power limit named by the driver: %s | %.0f us | %.1f million million calculations per second\n", name, f[f.size() / 2], f[0], f.back(), w[w.size() / 2], why & 4 ? "yes" : "no", us, work / us / 1e6); fflush(stdout); };
  loop("only products, values 1", 170.0 * 32 * 8 * 1024 * 8 * 4096, [&] { only_products<<<170 * 32, 256>>>(cC, 0x3f803f80u, 0x3f803f80u, 1024); });
  loop("matmul_tensor", 2.0 * n * n * n, ours); loop("matmul_early", 2.0 * n * n * n, early); loop("cuBLAS", 2.0 * n * n * n, library);
}
