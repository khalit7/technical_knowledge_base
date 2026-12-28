// Every variant of kernels.h on the page's whole numbers, where right means exactly right. The kernels without a barrier are launched five times.
#include "../../../src/world/kit.h"
#include "kernels.h"
int main() {
  auto go = [&](const char* name, int R, int K, int C, int T, bool turned, int times, auto launch) {
    std::vector<float> a((size_t)R * K), b((size_t)K * C), want((size_t)R * C);
    for (int i = 0; i < R * K; i++) a[i] = i * 7 % 23 - 11; for (int i = 0; i < K * C; i++) b[i] = i * 5 % 19 - 9;
    for (int r = 0; r < R; r++) for (int c = 0; c < C; c++) { float s = 0; for (int k = 0; k < K; k++) s += a[r * K + k] * (turned ? b[c * K + k] : b[k * C + c]); want[r * C + c] = s; }
    float *A = to_card(a), *B = to_card(b), *c = on_card<float>((size_t)R * C); printf("%s, %d x %d x %d: wrong", name, R, K, C);
    for (int t = 0; t < times; t++) { CHECK(cudaMemset(c, 255, 4 * (size_t)R * C)); launch(dim3((C + T - 1) / T, (R + T - 1) / T), dim3(T, T), A, B, c, R, K, C); LAUNCHED(); auto got = to_host(c, (size_t)R * C); int w = 0; for (size_t i = 0; i < got.size(); i++) w += got[i] != want[i]; printf(" %d", w); }
    printf(" of %d\n", R * C); cudaFree(A); cudaFree(B); cudaFree(c); };
#define K_(...) [](dim3 g, dim3 t, const float* A, const float* B, float* C, int r, int k, int c) { __VA_ARGS__<<<g, t>>>(A, B, C, r, k, c); }
  go("tiles of 8", 512, 256, 1024, 8, false, 1, K_(tiled<8>)); go("tiles of 32", 512, 256, 1024, 32, false, 1, K_(tiled<32>));
  go("turned, tiles of 16", 512, 1024, 256, 16, true, 1, K_(turned_b<16, 16>)); go("turned, tiles of 16, 17 places", 512, 1024, 256, 16, true, 1, K_(turned_b<16, 17>));
  go("turned, tiles of 32", 512, 1024, 256, 32, true, 1, K_(turned_b<32, 32>)); go("turned, tiles of 32, 33 places", 512, 1024, 256, 32, true, 1, K_(turned_b<32, 33>));
  go("turned, turned when stored", 512, 1024, 256, 32, true, 1, K_(turned_store<32>));
  go("turned, shuffled", 512, 1024, 256, 32, true, 1, K_(turned_xor));
  go("any size", 512, 256, 43, 16, false, 1, K_(tiled_any)); go("any size", 77, 59, 43, 16, false, 1, K_(tiled_any));
  go("without the first barrier", 512, 256, 1024, 16, false, 5, K_(one_barrier<2>)); go("without the second barrier", 512, 256, 1024, 16, false, 5, K_(one_barrier<1>)); go("without both", 512, 256, 1024, 16, false, 5, K_(one_barrier<0>)); go("with both", 512, 256, 1024, 16, false, 5, K_(one_barrier<3>));
}
