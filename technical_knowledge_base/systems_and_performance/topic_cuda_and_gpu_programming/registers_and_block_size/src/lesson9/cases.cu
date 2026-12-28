// The measurements of lesson 9. usage: ./cases <group>; every group is one program start. Times in µs: the median of 21 launches between two events, warm (kit.h).
// A line: group | thread blocks | threads in each | time | ... ; every answer is checked before it is timed.
#include "../../../src/world/kit.h"
#include "../../../shared_memory/src/lesson8/kernels.h"
#undef CHECK
#define main page_main
#include "launch_shapes.cu"
#undef main
__global__ void nothing() {}
// only calculations, each needs the one before; written 16 at a time
__global__ void work(float* y, int n, int steps) {
  int threads = gridDim.x * blockDim.x;
  for (int i = blockIdx.x * blockDim.x + threadIdx.x; i < n; i += threads) {
    float v = i;
    #pragma unroll 16
    for (int k = 0; k < steps; k++) v = v * 0.99f + 0.5f;
    y[i] = v;
  }
}
const int N = 1 << 28, M = 1 << 24, SMS = 170;
int main(int argc, char** argv) {
  std::string g = argv[1]; bool once = getenv("KIT_ONCE");
  if (g == "curve" || g == "start") {
    float *x = on_card<float>(N), *y = on_card<float>(N); fill<<<N / 256, 256>>>(x, N); LAUNCHED(); std::vector<float> want(N); for (int i = 0; i < N; i++) { float v = (i % 1000) * 0.5f; want[i] = v * v; }
    auto square = [&](int b, int t) { auto f = [&, b, t] { square_all<<<b, t>>>(x, y, N); }; if (!once) { CHECK(cudaMemset(y, 255, 4L * N)); f(); LAUNCHED(); if (largest_difference(to_host(y, N), want) != 0) { printf("WRONG %d x %d\n", b, t); exit(1); } } return card_ms(f) * 1e3; };
    if (g == "curve") for (auto [k, t] : std::vector<std::pair<int, int>>{{1, 32}, {1, 64}, {1, 128}, {1, 256}, {1, 512}, {1, 1024}, {2, 32}, {4, 32}, {8, 32}, {12, 32}, {16, 32}, {24, 32}, {32, 32}, {48, 32}, {2, 256}, {3, 256}, {4, 256}, {6, 256}, {3, 512}, {24, 64}}) {
      double us = square(SMS * k, t); printf("curve | %d | %d | %d warps per SM | %.1f\n", SMS * k, t, k * t / 32, us); }
    else for (int t : {4, 16, 32, 64, 96, 100, 128, 256, 512, 768, 1024}) { int b = (N + t - 1) / t; double us = square(b, t), e = card_ms([&] { nothing<<<b, t>>>(); }) * 1e3; printf("start | %d | %d | %.1f | nothing %.1f | %.2f thread blocks per ns\n", b, t, us, e, b / e / 1e3); }
  }
  if (g == "work" || g == "odd") {
    float* y = on_card<float>(M); const int steps = 4096; std::vector<float> first, want(1000); for (int i = 0; i < 1000; i++) { float v = i * 16777; for (int k = 0; k < steps; k++) v = fmaf(v, 0.99f, 0.5f); want[i] = v; }
    auto go = [&](int b, int t) { auto f = [&, b, t] { work<<<b, t>>>(y, M, steps); }; if (!once) { CHECK(cudaMemset(y, 255, 4L * M)); f(); LAUNCHED(); auto h = to_host(y, M); if (first.empty()) first = h; double d = largest_difference(h, first); for (int i = 0; i < 1000; i++) d = std::max(d, (double)fabsf(h[i * 16777] - want[i])); if (d > 0) { printf("WRONG %d x %d: %g\n", b, t, d); exit(1); } } return card_ms(f) * 1e3; };
    if (g == "work") for (auto [k, t] : std::vector<std::pair<int, int>>{{1, 32}, {2, 32}, {4, 32}, {8, 32}, {12, 32}, {16, 32}, {24, 32}, {1, 256}, {2, 256}, {4, 256}, {6, 256}}) { double us = go(SMS * k, t); printf("work | %d | %d | %d warps per SM | %.1f\n", SMS * k, t, k * t / 32, us); }
    else for (int t : {32, 40, 48, 64, 96, 100, 128, 200, 256}) { int b = (M + t - 1) / t; double us = go(b, t); printf("odd | %d | %d | %.1f\n", b, t, us); }
  }
  if (g == "rooms") {   // the same launch, but each thread block also reserves shared memory that nobody uses, so that fewer fit on an SM
    const int n = 4096; float *A = to_card(numbers((size_t)n * n, 1)), *C = on_card<float>((size_t)n * n), *D = to_card(numbers((size_t)n * n, 2)); std::vector<float> ref;
    auto go = [&](const char* name, auto k, dim3 grid, dim3 block, int own) {
      CHECK(cudaFuncSetAttribute(k, cudaFuncAttributeMaxDynamicSharedMemorySize, 101376 - own));
      for (int f = 1; f <= 6; f++) { int more = 102400 / f / 128 * 128 - 1024 - own, fit; CHECK(cudaOccupancyMaxActiveBlocksPerMultiprocessor(&fit, k, block.x * block.y, more)); if (fit != f) break;
        auto run = [&] { k<<<grid, block, more>>>(A, D, C, n, n, n); }; run(); LAUNCHED(); auto h = to_host(C, (size_t)n * n); if (ref.empty()) ref = h; if (largest_difference(h, ref) > 1e-3) { printf("WRONG %s\n", name); exit(1); }
        printf("rooms | %s | %d thread blocks at once | %.1f\n", name, f, card_ms(run) * 1e3); } };
    go("tiles of 16", tiled<16>, dim3(256, 256), dim3(16, 16), 2048); go("tiles of 32", tiled<32>, dim3(128, 128), dim3(32, 32), 8192);
  }
}
