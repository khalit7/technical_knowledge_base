// The times and counts of lesson 8 (random numbers from -1 to 1): every kernel at two sizes. usage: ./measure [first letters of a name]
// The answers are compared with cuBLAS here, and exactly, on whole numbers, in the page's programs and in exact.cu.
#include "../../../src/world/kit.h"
#include "../../../src/world/stages/matmul_patch.h"
#undef CHECK
#define main plain_main
#include "matmul_plain.cu"
#undef main
#undef CHECK
#define main tiled_main
#include "matmul_tiled.cu"
#undef main
#include "kernels.h"
#include <cublas_v2.h>
#include <cstring>
int main(int n, char** v) {
  cublasHandle_t lib; cublasCreate(&lib);
  struct { int R, K, C; } sizes[] = {{512, 256, 1024}, {4096, 4096, 4096}};
  for (auto z : sizes) for (int turned = 0; turned < 2; turned++) {
    // turned: the way back of the same layer, (512 x 1024) @ (256 x 1024) turned
    const int R = z.R, K = turned ? z.C : z.K, C = turned ? z.K : z.C;
    float *A = to_card(numbers((size_t)R * K, 1)), *B = to_card(numbers((size_t)K * C, 2)), *c = on_card<float>((size_t)R * C), one = 1, zero = 0;
    auto dll = [&] { cublasSgemm(lib, turned ? CUBLAS_OP_T : CUBLAS_OP_N, CUBLAS_OP_N, C, R, K, &one, B, turned ? K : C, A, K, &zero, c, C); };
    dll(); auto want = to_host(c, (size_t)R * C); snprintf(SIZE, 64, ", %d x %d x %d", R, K, C);
    auto go = [&](const char* name, auto launch) {
      if (n > 1 && strncmp(v[1], name, strlen(v[1]))) return;
      CHECK(cudaMemset(c, 255, 4 * (size_t)R * C)); if (!getenv("KIT_ONCE")) { launch(); LAUNCHED(); answer(name, largest_difference(to_host(c, (size_t)R * C), want), "cuBLAS"); }
      double ms = card_ms(launch); if (ms) report(name, ms, 4.0 * ((double)R * K + (double)K * C + (double)R * C), 2.0 * R * K * C); else printf("count | %s%s\n", name, SIZE); };
    auto side = [&](int t) { return dim3(C / t, R / t); };
    if (turned) {
      go("turned, cuBLAS", dll);
      go("turned, tiles of 16", [&] { turned_b<16, 16><<<side(16), dim3(16, 16)>>>(A, B, c, R, K, C); });
      go("turned, tiles of 16, 17 places", [&] { turned_b<16, 17><<<side(16), dim3(16, 16)>>>(A, B, c, R, K, C); });
      go("turned, tiles of 32", [&] { turned_b<32, 32><<<side(32), dim3(32, 32)>>>(A, B, c, R, K, C); });
      go("turned, tiles of 32, 33 places", [&] { turned_b<32, 33><<<side(32), dim3(32, 32)>>>(A, B, c, R, K, C); });
      go("turned, tiles of 32, turned when stored", [&] { turned_store<32><<<side(32), dim3(32, 32)>>>(A, B, c, R, K, C); });
      go("turned, shuffled", [&] { turned_xor<<<side(32), dim3(32, 32)>>>(A, B, c, R, K, C); });
    } else {
      go("cuBLAS", dll);
      go("plain 1 x 256", [&] { matmul<<<dim3(C / 256, R), 256>>>(A, B, c, R, K, C); });
      go("plain 8 x 8", [&] { matmul<<<side(8), dim3(8, 8)>>>(A, B, c, R, K, C); });
      go("plain 16 x 16", [&] { matmul<<<side(16), dim3(16, 16)>>>(A, B, c, R, K, C); });
      go("plain 32 x 32", [&] { matmul<<<side(32), dim3(32, 32)>>>(A, B, c, R, K, C); });
      go("tiles of 8", [&] { tiled<8><<<side(8), dim3(8, 8)>>>(A, B, c, R, K, C); });
      go("tiles of 16", [&] { matmul_tiled<<<side(16), dim3(16, 16)>>>(A, B, c, R, K, C); });
      go("tiles of 32", [&] { tiled<32><<<side(32), dim3(32, 32)>>>(A, B, c, R, K, C); });
      go("4 x 4 per thread", [&] { matmul_patch<4, 64, 32><<<side(64), 256>>>(A, B, c, R, K, C); });
    }
    cudaFree(A); cudaFree(B); cudaFree(c);
  }
}
