// Lesson 9, runs added after the first review. usage: ./more <group>. Times in µs: the median of 21 launches between two events, warm (kit.h). Answers are checked before they are timed.
#include "../../../src/world/kit.h"
__global__ void fill(float* x, int n) { int i = blockIdx.x * blockDim.x + threadIdx.x; if (i < n) x[i] = (i % 1000) * 0.5f; }
// the squares of launch_shapes.cu, with S calculations in a chain between the read and the write
template <int S> __global__ void squares(const float* x, float* y, int n, float c) {
  int threads = gridDim.x * blockDim.x;
  for (int i = blockIdx.x * blockDim.x + threadIdx.x; i < n; i += threads) { float v = x[i];
    #pragma unroll
    for (int k = 0; k < S; k++) v = v * c + 0.5f;
    y[i] = v * v; }
}
__global__ void square(const float* x, float* y, int n) { int i = blockIdx.x * blockDim.x + threadIdx.x; if (i < n) y[i] = x[i] * x[i]; }
__global__ void nothing() {}
// the squares, and when each thread block began and ended (ns, the card's clock for the whole chip)
inline __device__ long long stamp() { long long t; asm volatile("mov.u64 %0, %%globaltimer;" : "=l"(t)); return t; }
__global__ void stamped(const float* x, float* y, int n, long long* t0, long long* t1, int* sm) {
  if (threadIdx.x == 0) { t0[blockIdx.x] = stamp(); unsigned s; asm("mov.u32 %0, %%smid;" : "=r"(s)); sm[blockIdx.x] = s; }
  int threads = gridDim.x * blockDim.x;
  for (int i = blockIdx.x * blockDim.x + threadIdx.x; i < n; i += threads) y[i] = x[i] * x[i];
  __syncthreads();
  if (threadIdx.x == 0) t1[blockIdx.x] = stamp();
}
// the kernel of matmul_patch.cu for S x S threads with P x P results each
template <int S, int P> __global__ void patch(const float* A, const float* B, float* C, int rows, int inner, int cols) {
  const int T = S * P; __shared__ float a[32][T], b[32][T];
  int me = threadIdx.y * S + threadIdx.x, row = blockIdx.y * T, col = blockIdx.x * T, r = threadIdx.y * P, c = threadIdx.x * P; float sum[P][P] = {};
  for (int first = 0; first < inner; first += 32) {
    for (int i = me; i < 32 * T; i += S * S) { a[i % 32][i / 32] = A[(row + i / 32) * inner + first + i % 32]; b[i / T][i % T] = B[(first + i / T) * cols + col + i % T]; }
    __syncthreads();
    for (int k = 0; k < 32; k++) {
      #pragma unroll
      for (int i = 0; i < P; i++)
        #pragma unroll
        for (int j = 0; j < P; j++) sum[i][j] += a[k][r + i] * b[k][c + j]; }
    __syncthreads(); }
  for (int i = 0; i < P; i++) for (int j = 0; j < P; j++) C[(row + r + i) * cols + col + c + j] = sum[i][j];
}
const int N = 1 << 28, G = 170, n = 4096; std::vector<float> ref; float *A, *B, *C;
// want: how many thread blocks may be on an SM at once (the rest of the room is taken by shared memory that nobody uses); 0: as many as fit
template <int S, int P> void fair(int want) {
  auto k = patch<S, P>; const int T = S * P; cudaFuncAttributes q; CHECK(cudaFuncGetAttributes(&q, k)); int own = q.sharedSizeBytes, more = 0, fit;
  if (want) { CHECK(cudaFuncSetAttribute(k, cudaFuncAttributeMaxDynamicSharedMemorySize, 101376 - own)); more = 102400 / want / 128 * 128 - 1024 - own; }
  CHECK(cudaOccupancyMaxActiveBlocksPerMultiprocessor(&fit, k, S * S, more)); if (want && fit != want) { printf("fit %d\n", fit); exit(1); }
  auto run = [&] { k<<<dim3(n / T, n / T), dim3(S, S), more>>>(A, B, C, n, n, n); }; run(); LAUNCHED(); if (getenv("KIT_ONCE")) { CHECK(cudaDeviceSynchronize()); return; }
  auto h = to_host(C, (size_t)n * n); if (ref.empty()) ref = h; if (largest_difference(h, ref) > 1e-3) { printf("WRONG\n"); exit(1); }
  printf("fair | %d | %d x 32 | %d | %d | %d | %.0f\n", P, T, q.numRegs, fit, fit * S * S, card_ms(run) * 1e3);
}
int main(int argc, char** argv) {
  std::string g = argv[1];
  if (g == "fair") { A = to_card(numbers((size_t)n * n, 1)); B = to_card(numbers((size_t)n * n, 2)); C = on_card<float>((size_t)n * n); fair<16, 1>(4); fair<32, 1>(0); fair<16, 2>(4); fair<16, 4>(2); fair<16, 8>(0); return 0; }
  float *x = on_card<float>(N), *y = on_card<float>(N); fill<<<N / 256, 256>>>(x, N); LAUNCHED();
  if (g == "load") {
    for (int w : {12, 13, 14, 15, 16}) printf("load | %d warps on an SM | %.0f\n", w, card_ms([&] { squares<0><<<G * w, 32>>>(x, y, N, .99f); }) * 1e3);
    for (int t : {384, 512, 768}) printf("load, 50 calculations more | %d warps on an SM | %.0f\n", t / 32, card_ms([&] { squares<50><<<t == 768 ? G * 3 : G, t == 768 ? 256 : t>>>(x, y, N, .99f); }) * 1e3);
    for (int t : {384, 768}) printf("load, thread blocks of %d | %d warps on an SM | %.0f\n", t == 768 ? 256 : t, t / 32, card_ms([&] { squares<0><<<t == 768 ? G * 3 : G, t == 768 ? 256 : t>>>(x, y, N, .99f); }) * 1e3);
    int m = 1 << 24; printf("one thread | %d squares | %.0f\n", m, card_ms([&] { squares<0><<<1, 1>>>(x, y, m, 1.f); }, 5) * 1e3); }
  if (g == "jump") { int m = 10000000; for (int t : {128, 256, 512, 640, 768, 800, 896, 1024}) { int b = (m + t - 1) / t, fit; CHECK(cudaOccupancyMaxActiveBlocksPerMultiprocessor(&fit, square, t, 0)); double u = card_ms([&] { square<<<b, t>>>(x, y, m); }) * 1e3, e = card_ms([&] { nothing<<<b, t>>>(); }) * 1e3; printf("jump | %d | %d | fit %d | %.1f | nothing %.1f\n", t, b, fit, u, e); } }
  // one thread for each number, and at most f thread blocks on an SM (the rest of the room is taken by shared memory that nobody uses; 0: as many as fit)
  if (g == "short") { CHECK(cudaFuncSetAttribute(square, cudaFuncAttributeMaxDynamicSharedMemorySize, 101376));
    int cases[][3] = {{N, 256, 1}, {N, 256, 2}, {N, 256, 3}, {N, 256, 6}, {N, 256, 0}, {10000000, 768, 0}, {10000000, 768, 1}, {10000000, 800, 0}};
    for (auto& q : cases) { int m = q[0], t = q[1], f = q[2], fit, more = f ? 102400 / f / 128 * 128 - 1024 : 0, b = (m + t - 1) / t; CHECK(cudaOccupancyMaxActiveBlocksPerMultiprocessor(&fit, square, t, more)); if (f && fit != f) { printf("fit %d\n", fit); exit(1); }
      CHECK(cudaMemset(y, 255, 4L * N)); square<<<b, t, more>>>(x, y, m); LAUNCHED(); auto h = to_host(y, m); for (int i = 0; i < m; i++) { float v = (i % 1000) * 0.5f; if (h[i] != v * v) { printf("WRONG\n"); exit(1); } }
      printf("short | %d squares | %d | %s fit %d | %d warps | %.1f\n", m, t, f ? "held to" : "free", fit, fit * t / 32, card_ms([&] { square<<<b, t, more>>>(x, y, m); }) * 1e3); } }
  if (g == "ends") for (auto [b, t] : std::vector<std::pair<int, int>>{{G, 1024}, {1 << 20, 256}, {G * 32, 32}}) {
    auto *t0 = on_card<long long>(b), *t1 = on_card<long long>(b); int* sm = on_card<int>(b); double u = card_ms([&] { stamped<<<b, t>>>(x, y, N, t0, t1, sm); }) * 1e3; auto s = to_host(t0, b), e = to_host(t1, b); auto id = to_host(sm, b); long long zero = *std::min_element(s.begin(), s.end());
    std::vector<double> last(G, 0), st; for (int i = 0; i < b; i++) { last.at(id[i]) = std::max(last.at(id[i]), (e[i] - zero) / 1e3); st.push_back((s[i] - zero) / 1e3); } std::sort(last.begin(), last.end()); std::sort(st.begin(), st.end());
    printf("ends | %d x %d | %.0f | SMs done: first %.0f, last %.0f", b, t, u, last[0], last[G - 1]); if (b == G * 32) printf(" | thread block 4080 begins at %.0f, 4081 at %.0f, first ends at %.0f", st[4079], st[4080], (*std::min_element(e.begin(), e.end()) - zero) / 1e3); printf("\n"); }
}
