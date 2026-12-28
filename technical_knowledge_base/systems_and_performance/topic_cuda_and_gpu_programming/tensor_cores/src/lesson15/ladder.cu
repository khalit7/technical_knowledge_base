// The rungs of section 6, all against cuBLAS (every result): how the numbers come into shared memory, and from there into the registers.
// One program for all tables of the section: the large matmul with every rung, eleven other sizes with the page's kernels, and the GPT's wide layer, there also cuBLAS in 32 bits.
#include "bench.h"
__device__ unsigned pair(bf16 low, bf16 high) { __align__(4) bf16 two[2] = {low, high}; return *(unsigned*)two; }
// FETCH 1: one number with each read; 8: eight with one read, each written before the next is read; 9: four reads, then four writes.  DEAL 0: pairs by plain reads of the tiles; 1: ldmatrix
template <int FETCH, int DEAL> __global__ void rung(const bf16* A, const bf16* B, float* C, int rows, int inner, int cols) {
  __shared__ __align__(16) bf16 a[T][16], b[16][T];
  int me = threadIdx.x, warp = me / 32, lane = me % 32, g = lane / 4, p = lane % 4 * 2, row = blockIdx.y * T, col = blockIdx.x * T, r = warp / 2 * 64, c = warp % 2 * 64;
  float sum[4][8][4] = {};
  for (int first = 0; first < inner; first += 16) {
    if (FETCH == 1) for (int i = me; i < 16 * T; i += 128) { a[i / 16][i % 16] = A[(row + i / 16) * inner + first + i % 16]; b[i / T][i % T] = B[(first + i / T) * cols + col + i % T]; }
    if (FETCH == 8) for (int i = me * 8; i < 16 * T; i += 1024) { *(float4*)&a[i / 16][i % 16] = *(const float4*)&A[(row + i / 16) * inner + first + i % 16]; *(float4*)&b[i / T][i % T] = *(const float4*)&B[(first + i / T) * cols + col + i % T]; }
    if (FETCH == 9) { float4 na[2], nb[2]; for (int j = 0; j < 2; j++) { int i = me * 8 + j * 1024; na[j] = *(const float4*)&A[(row + i / 16) * inner + first + i % 16]; nb[j] = *(const float4*)&B[(first + i / T) * cols + col + i % T]; }
      for (int j = 0; j < 2; j++) { int i = me * 8 + j * 1024; *(float4*)&a[i / 16][i % 16] = na[j]; *(float4*)&b[i / T][i % T] = nb[j]; } }
    __syncthreads();
    unsigned x[4][4], y[4][4];
    if (DEAL) { for (int m = 0; m < 4; m++) deal_rows(x[m], &a[r + m * 16 + lane % 16][lane / 16 * 8]); for (int q = 0; q < 4; q++) deal_columns(y[q], &b[lane % 16][c + q * 16 + lane / 16 * 8]); }
    else {
      #pragma unroll
      for (int m = 0; m < 4; m++)
        #pragma unroll
        for (int i = 0; i < 4; i++) { const bf16* q = &a[r + m * 16 + g + i % 2 * 8][p + i / 2 * 8]; x[m][i] = pair(q[0], q[1]); }
      #pragma unroll
      for (int q = 0; q < 8; q++)
        #pragma unroll
        for (int i = 0; i < 2; i++) y[q / 2][q % 2 * 2 + i] = pair(b[p + i * 8][c + q * 8 + g], b[p + i * 8 + 1][c + q * 8 + g]);
    }
    #pragma unroll
    for (int m = 0; m < 4; m++)
      #pragma unroll
      for (int q = 0; q < 8; q++) tensor_core(sum[m][q], x[m], &y[q / 2][q % 2 * 2]);
    __syncthreads();
  }
  for (int m = 0; m < 4; m++) for (int q = 0; q < 8; q++) for (int i = 0; i < 4; i++) C[(row + r + m * 16 + g + i / 2 * 8) * cols + col + c + q * 8 + p + i % 2] = sum[m][q][i];
}
int main() {
  BLAS(cublasCreate(&handle));
  auto size = [&](int R, int K, int N, bool all) {
    bf16 *a = randoms<bf16>((size_t)R * K, 1), *b = randoms<bf16>((size_t)K * N, 2); float *o = room<float>((size_t)R * N), *l = room<float>((size_t)R * N);
    if (once()) { CHECK(cudaMemset(o, 0, 4)); }
    double tl = middle([&] { cublas(handle, a, b, l, R, K, N); }); std::vector<float> w; if (!once()) w = back(l, (size_t)R * N);
    auto go = [&](const char* name, Launch f) { if (!once()) CHECK(cudaMemset(o, 255, (size_t)R * N * 4)); double t = middle(f); printf("%d x %d x %d | %s | %.1f us | largest difference from cuBLAS %.2g\n", R, K, N, name, t, once() ? 0 : most(back(o, (size_t)R * N), w)); fflush(stdout); };
    dim3 grid(N / T, R / T);
    if (all) { go("one number each, plain", [&] { rung<1, 0><<<grid, 128>>>(a, b, o, R, K, N); }); go("eight, plain", [&] { rung<8, 0><<<grid, 128>>>(a, b, o, R, K, N); }); go("four reads first, plain", [&] { rung<9, 0><<<grid, 128>>>(a, b, o, R, K, N); }); go("eight, ldmatrix", [&] { rung<8, 1><<<grid, 128>>>(a, b, o, R, K, N); }); }
    go("four reads first, ldmatrix", [&] { matmul_tensor<<<grid, 128>>>(a, b, o, R, K, N); }); go("early", [&] { matmul_early<<<grid, 128>>>(a, b, o, R, K, N); });
    printf("%d x %d x %d | cuBLAS | %.1f us\n", R, K, N, tl); cudaFree(a); cudaFree(b); cudaFree(o); cudaFree(l); };
  if (once()) { size(4096, 4096, 4096, true); return 0; }          // for the profiler
  size(2048, 2048, 2048, false); size(4096, 4096, 4096, true); for (int R : {2560, 2688, 2816, 3712, 3840, 3968, 4224, 5376, 5504}) size(R, 4096, 4096, false);
  size(8192, 8192, 8192, false); size(512, 256, 1024, false);
  const int R = 512, K = 256, N = 1024; float *fa = randoms<float>(R * K, 1), *fb = randoms<float>(K * N, 2), *l = room<float>(R * N), one = 1, zero = 0;
  printf("%d x %d x %d | cuBLAS in 32 bits | %.1f us\n", R, K, N, middle([&] { BLAS(cublasSgemm(handle, CUBLAS_OP_N, CUBLAS_OP_N, N, R, K, &one, fb, N, fa, K, &zero, l, N)); }));
}
