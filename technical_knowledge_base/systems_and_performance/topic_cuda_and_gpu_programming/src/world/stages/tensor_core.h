// Lesson 15: one tensor-core instruction, and a small matmul built from it. Numbers go in with 16 bits (half) and are added up in 32 bits.
#pragma once
#include <cuda_fp16.h>

// C (16 x 8) += A (16 x 16) times B (16 x 8): 2,048 multiply-and-adds in one instruction of one warp.
// The 32 lanes hold the matrices between them. With g = lane / 4 (0 to 7) and t = lane % 4 (0 to 3) a lane holds
//   of C, 4 numbers of 32 bit: (g, 2t), (g, 2t + 1), (g + 8, 2t), (g + 8, 2t + 1)                                   as (row, col)
//   of A, 4 pairs of halves:   row g, k = 2t and 2t + 1;  row g + 8, the same k;  row g, k = 2t + 8 and 2t + 9;  row g + 8, the same k
//   of B, 2 pairs of halves:   column g, k = 2t and 2t + 1;  column g, k = 2t + 8 and 2t + 9
__device__ inline void mma(float (&c)[4], const unsigned (&a)[4], unsigned b0, unsigned b1) {
  asm volatile("mma.sync.aligned.m16n8k16.row.col.f32.f16.f16.f32 {%0,%1,%2,%3}, {%4,%5,%6,%7}, {%8,%9}, {%0,%1,%2,%3};"
               : "+f"(c[0]), "+f"(c[1]), "+f"(c[2]), "+f"(c[3]) : "r"(a[0]), "r"(a[1]), "r"(a[2]), "r"(a[3]), "r"(b0), "r"(b1));
}

// A thread block of 256 (8 warps) makes 128 x 128 results; each warp a patch of 32 x 64. 16 columns of A and 16 rows of B are fetched at a time,
// always one step ahead: while the tensor cores work on one pair of tiles, the next one is already on its way into registers.
__global__ void matmul_tensor(const half* A, const half* B, float* C, int rows, int inner, int cols) {
  const int T = 128, D = 16, MR = 2, NC = 8;                    // a warp keeps 2 x 8 results of the instruction: 2 x 8 x 4 = 64 registers per lane
  __shared__ __align__(16) half a[T][D], b[T][D];               // both with k running fastest, so that a pair of halves is one read; b is stored turned: b[col][k]
  const int me = threadIdx.x, warp = me / 32, lane = me % 32, g = lane / 4, t = lane % 4, row = blockIdx.y * T, col = blockIdx.x * T, r0 = warp / 2 * 32, c0 = warp % 2 * 64;
  float c[MR][NC][4] = {};
  half na[T * D / 256], nb[T * D / 256];                        // my share of the next tiles: 8 numbers each
  auto fetch = [&](int d) {
    #pragma unroll
    for (int q = 0; q < T * D / 256; q++) { const int i = me + 256 * q; nb[q] = B[(size_t)(d + i / T) * cols + col + i % T]; na[q] = A[(size_t)(row + i / D) * inner + d + i % D]; }
  };
  fetch(0);
  for (int d = 0; d < inner; d += D) {
    #pragma unroll
    for (int q = 0; q < T * D / 256; q++) { const int i = me + 256 * q; b[i % T][i / T] = nb[q]; a[i / D][i % D] = na[q]; }
    __syncthreads();                                            // both tiles are complete
    if (d + D < inner) fetch(d + D);                            // ask for the next ones now, use them later
    #pragma unroll
    for (int k = 0; k < D; k += 16) {
      auto pair = [](const half* p) { return *(const unsigned*)p; };
      unsigned x[MR][4], y[NC][2];
      #pragma unroll
      for (int m = 0; m < MR; m++) { const int r = r0 + 16 * m + g; x[m][0] = pair(&a[r][k + 2 * t]); x[m][1] = pair(&a[r + 8][k + 2 * t]); x[m][2] = pair(&a[r][k + 2 * t + 8]); x[m][3] = pair(&a[r + 8][k + 2 * t + 8]); }
      #pragma unroll
      for (int n = 0; n < NC; n++) { const int q = c0 + 8 * n + g; y[n][0] = pair(&b[q][k + 2 * t]); y[n][1] = pair(&b[q][k + 2 * t + 8]); }
      #pragma unroll
      for (int m = 0; m < MR; m++)
        #pragma unroll
        for (int n = 0; n < NC; n++) mma(c[m][n], x[m], y[n][0], y[n][1]);
    }
    __syncthreads();
  }
  for (int m = 0; m < MR; m++) for (int n = 0; n < NC; n++) for (int i = 0; i < 4; i++)
    C[(size_t)(row + r0 + 16 * m + g + i / 2 * 8) * cols + col + c0 + 8 * n + 2 * t + i % 2] = c[m][n][i];
}
