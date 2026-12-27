// build: -L$CUDA_HOME/lib -l:libcublas.so.13 -Xlinker -rpath=$CUDA_HOME/lib
// Lesson 14: our matmul against cuBLAS, both in 32 bit, on the GPT's wide layer and on larger ones.
// counters: l1tex__m_xbar2l1tex_read_bytes.sum,smsp__inst_executed.sum,smsp__inst_executed_op_shared_ld.sum,sm__cycles_elapsed.max
#include "../kit.h"
#include "matmul_patch.h"
#include <cublas_v2.h>
#define BLAS(call) do { cublasStatus_t s_ = (call); if (s_ != CUBLAS_STATUS_SUCCESS) { printf("FAILED %s: %s\n", #call, cublasGetStatusString(s_)); exit(1); } } while (0)

int main() {
  cublasHandle_t cublas; BLAS(cublasCreate(&cublas)); int v; BLAS(cublasGetVersion(cublas, &v)); printf("cuBLAS %d\n", v);
  struct { int R, K, C; } sizes[] = {{512, 256, 1024}, {2048, 2048, 2048}, {4096, 4096, 4096}, {8192, 8192, 8192}};
  for (auto z : sizes) {
    const int R = z.R, K = z.K, C = z.C;
    float *A = to_card(numbers((size_t)R * K, 1)), *B = to_card(numbers((size_t)K * C, 2)), *c = on_card<float>((size_t)R * C), one = 1, zero = 0; const double bytes = 4.0 * ((double)R * K + (double)K * C + (double)R * C), calc = 2.0 * R * K * C; char s[80];
    // cuBLAS counts column by column. Our C = A B, row by row, is its C' = B' A': so B goes first and the sizes change places.
    auto lib = [&] { BLAS(cublasSgemm(cublas, CUBLAS_OP_N, CUBLAS_OP_N, C, R, K, &one, B, C, A, K, &zero, c, C)); };
    auto p4 = [&] { matmul_patch<4, 64, 32><<<dim3(C / 64, R / 64), 256>>>(A, B, c, R, K, C); };
    auto p8 = [&] { matmul_patch<8, 128, 16><<<dim3(C / 128, R / 128), 256>>>(A, B, c, R, K, C); };
    lib(); auto want = to_host(c, (size_t)R * C);
    p4(); LAUNCHED(); printf("%d x %d x %d: %.0f multiplications\n", R, K, C, calc / 2); answer("ours, 4 x 4 per thread", largest_difference(to_host(c, (size_t)R * C), want), "cuBLAS");
    p8(); LAUNCHED(); answer("ours, 8 x 8 per thread", largest_difference(to_host(c, (size_t)R * C), want), "cuBLAS");
    snprintf(s, 80, "%d x %d x %d, ours, 4 x 4 per thread", R, K, C); report(s, card_ms(p4), bytes, calc);
    snprintf(s, 80, "%d x %d x %d, ours, 8 x 8 per thread", R, K, C); report(s, card_ms(p8), bytes, calc);
    snprintf(s, 80, "%d x %d x %d, cuBLAS", R, K, C); report(s, card_ms(lib), bytes, calc);
    cudaFree(A); cudaFree(B); cudaFree(c);
  }
}
