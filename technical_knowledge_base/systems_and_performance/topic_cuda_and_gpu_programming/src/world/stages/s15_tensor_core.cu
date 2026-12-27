// build: -L$CUDA_HOME/lib -l:libcublas.so.13 -Xlinker -rpath=$CUDA_HOME/lib
// Lesson 15: one product of 16 x 16 times 16 x 8 with one instruction, then a small matmul built from it, against cuBLAS.
// counters: l1tex__m_xbar2l1tex_read_bytes.sum,smsp__inst_executed.sum,smsp__inst_executed_op_shared_ld.sum,sm__cycles_elapsed.max
#include "../kit.h"
#include "tensor_core.h"
#include <cublas_v2.h>

// one warp, one instruction. A and B lie row by row; every lane fetches its own pieces
__global__ void one_product(const half* A, const half* B, float* C) {
  const int g = threadIdx.x / 4, t = threadIdx.x % 4; float c[4] = {}; unsigned a[4], b[2];
  auto pair = [](half lo, half hi) { half2 h = __halves2half2(lo, hi); return *(unsigned*)&h; };
  for (int i = 0; i < 4; i++) { int r = g + i % 2 * 8, k = 2 * t + i / 2 * 8; a[i] = pair(A[r * 16 + k], A[r * 16 + k + 1]); }
  for (int i = 0; i < 2; i++) { int k = 2 * t + i * 8; b[i] = pair(B[k * 8 + g], B[(k + 1) * 8 + g]); }
  mma(c, a, b[0], b[1]);
  for (int i = 0; i < 4; i++) C[(g + i / 2 * 8) * 8 + 2 * t + i % 2] = c[i];
}
// the tensor cores' own limit: 8 products after each other in every round, and no memory
__global__ void only_products(float* never, unsigned a, unsigned b, int rounds) {
  float c[8][4] = {}; unsigned x[4] = {a, a, a, a};
  for (int r = 0; r < rounds; r++)
    #pragma unroll
    for (int i = 0; i < 8; i++) mma(c[i], x, b, b);
  float s = 0; for (auto& p : c) for (float v : p) s += v; if (s == 12345.678f) *never = s;
}
std::vector<half> halves(const std::vector<float>& v) { std::vector<half> h(v.size()); for (size_t i = 0; i < v.size(); i++) h[i] = __float2half(v[i]); return h; }

int main() {
  {
    std::vector<float> a(256), b(128); std::vector<double> w(128);                    // small whole numbers: the answer must be exact
    for (int i = 0; i < 256; i++) a[i] = i % 7 - 3; for (int i = 0; i < 128; i++) b[i] = i % 5 - 1;
    for (int r = 0; r < 16; r++) for (int c = 0; c < 8; c++) for (int k = 0; k < 16; k++) w[r * 8 + c] += a[r * 16 + k] * b[k * 8 + c];
    float* C = on_card<float>(128); one_product<<<1, 32>>>(to_card(halves(a)), to_card(halves(b)), C); LAUNCHED();
    answer("one instruction, 16 x 16 times 16 x 8 = 2,048 multiplications", largest_difference(to_host(C, 128), w), "a loop");
  }
  float* never = on_card<float>(1); const double work = 170.0 * 32 * 8 * 4096 * 8 * 2 * 2048;      // 170 x 32 thread blocks of 8 warps, 4,096 rounds of 8 instructions of 2,048 multiply-and-adds
  const double t = card_ms([&] { only_products<<<170 * 32, 256>>>(never, 0x3C003C00u, 0x3C003C00u, 4096); }), found = work / t * 1e3;
  if (t > 0) printf("limit | %.0f calculations on tensor cores and no memory | %.1f µs | %.0f thousand billion per second\n", work, t * 1e3, found / 1e12);
  cublasHandle_t cublas; cublasCreate(&cublas);
  struct { int R, K, C; } sizes[] = {{512, 256, 1024}, {2048, 2048, 2048}, {4096, 4096, 4096}, {8192, 8192, 8192}};
  for (auto z : sizes) {
    const int R = z.R, K = z.K, C = z.C; const double calc = 2.0 * R * K * C, bytes = 2.0 * R * K + 2.0 * K * C + 4.0 * R * C; char s[80];
    auto fa = numbers((size_t)R * K, 1), fb = numbers((size_t)K * C, 2);
    half *A = to_card(halves(fa)), *B = to_card(halves(fb)); float *c = on_card<float>((size_t)R * C), *l = on_card<float>((size_t)R * C);
    printf("%d x %d x %d\n", R, K, C);
    auto ours = [&] { matmul_tensor<<<dim3(C / 128, R / 128), 256>>>(A, B, c, R, K, C); }; ours(); LAUNCHED();
    if (R == 512) { std::vector<double> w(R * C); for (int i = 0; i < R; i++) for (int k = 0; k < K; k++) for (int j = 0; j < C; j++) w[i * C + j] += (double)__half2float(__float2half(fa[i * K + k])) * __half2float(__float2half(fb[k * C + j]));
      answer("ours, tensor cores", largest_difference(to_host(c, R * C), w), "a loop in 64 bit"); }
    const float one = 1, zero = 0;                                 // cuBLAS with the same types: 16 bits in, 32 bits added up and out
    auto lib = [&] { cublasStatus_t e = cublasGemmEx(cublas, CUBLAS_OP_N, CUBLAS_OP_N, C, R, K, &one, B, CUDA_R_16F, C, A, CUDA_R_16F, K, &zero, l, CUDA_R_32F, C, CUBLAS_COMPUTE_32F, CUBLAS_GEMM_DEFAULT_TENSOR_OP); if (e) { printf("FAILED %s\n", cublasGetStatusString(e)); exit(1); } };
    lib(); LAUNCHED(); answer("ours, tensor cores", largest_difference(to_host(c, (size_t)R * C), to_host(l, (size_t)R * C)), "cuBLAS with 16 bits in, 32 out");
    snprintf(s, 80, "%d x %d x %d, ours, tensor cores", R, K, C); report(s, card_ms(ours), bytes, calc, found);
    snprintf(s, 80, "%d x %d x %d, cuBLAS", R, K, C); report(s, card_ms(lib), bytes, calc, found);
    cudaFree(A); cudaFree(B); cudaFree(c); cudaFree(l);
  }
}
