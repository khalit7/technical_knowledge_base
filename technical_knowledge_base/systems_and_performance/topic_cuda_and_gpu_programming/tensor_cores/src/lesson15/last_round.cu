// Section 6: the cost of the last round. matmul_early with its thread blocks in one row, so that any number of them can be launched; the same with 128 x 64 results for each thread block.
#include "bench.h"
// W: columns that a thread block makes (128 or 64); each warp makes 64 x W / 2 results
template <int W> __global__ void in_a_row(const bf16* A, const bf16* B, float* C, int inner, int cols, int across) {
  __shared__ __align__(16) bf16 a[128][16], b[16][W]; constexpr int P = W / 16, RB = W / 64;       // patches across for a warp; reads of B for a thread
  int me = threadIdx.x, warp = me / 32, lane = me % 32, row = blockIdx.x / across * 128, col = blockIdx.x % across * W, r = warp / 2 * 64, c = warp % 2 * (W / 2);
  float sum[4][P][4] = {}; float4 na[2], nb[RB];
  for (int first = -16; first < inner; first += 16) {
    if (first >= 0) { for (int j = 0; j < 2; j++) { int i = me * 8 + j * 1024; *(float4*)&a[i / 16][i % 16] = na[j]; } for (int j = 0; j < RB; j++) { int i = me * 8 + j * 1024; *(float4*)&b[i / W][i % W] = nb[j]; } __syncthreads(); }
    if (first + 16 < inner) { for (int j = 0; j < 2; j++) { int i = me * 8 + j * 1024; na[j] = *(const float4*)&A[(row + i / 16) * inner + first + 16 + i % 16]; } for (int j = 0; j < RB; j++) { int i = me * 8 + j * 1024; nb[j] = *(const float4*)&B[(first + 16 + i / W) * cols + col + i % W]; } }
    if (first >= 0) {
      unsigned x[4][4], y[P / 2][4]; for (int m = 0; m < 4; m++) deal_rows(x[m], &a[r + m * 16 + lane % 16][lane / 16 * 8]); for (int q = 0; q < P / 2; q++) deal_columns(y[q], &b[lane % 16][c + q * 16 + lane / 16 * 8]);
      #pragma unroll
      for (int m = 0; m < 4; m++)
        #pragma unroll
        for (int q = 0; q < P; q++) tensor_core(sum[m][q], x[m], &y[q / 2][q % 2 * 2]);
      __syncthreads();
    }
  }
  int g = lane / 4, p = lane % 4 * 2; for (int m = 0; m < 4; m++) for (int q = 0; q < P; q++) for (int i = 0; i < 4; i++) C[(row + r + m * 16 + g + i / 2 * 8) * cols + col + c + q * 8 + p + i % 2] = sum[m][q][i];
}
int main() {
  BLAS(cublasCreate(&handle)); const size_t N2 = (size_t)n * n; bf16 *a = randoms<bf16>(N2, 1), *b = randoms<bf16>(N2, 2); float *o = room<float>(N2), *l = room<float>(N2); std::vector<float> w; cublas(handle, a, b, l, n, n, n); w = back(l, N2);
  auto go = [&](int W, int blocks) { CHECK(cudaMemset(o, 255, N2 * 4)); double t = middle([&] { if (W == 128) in_a_row<128><<<blocks, 128>>>(a, b, o, n, n, 32); else in_a_row<64><<<blocks, 128>>>(a, b, o, n, n, 64); }); const bool all = blocks == n / 128 * (n / W); printf("128 x %d results | %d thread blocks | %.1f us | %s\n", W, blocks, t, once() || !all ? "a part of C" : most(back(o, N2), w) == 0 ? "all results equal to cuBLAS" : "WRONG"); fflush(stdout); };
  if (!once()) for (int k : {1, 170, 340, 680, 1020, 1021}) go(128, k); go(128, 1024); go(64, 2048);
  if (once()) cublas(handle, a, b, l, 512, 256, 1024);          // for the profiler: how many thread blocks does it launch?
}
