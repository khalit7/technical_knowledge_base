// Lessons 8 and 14: the tiled matmul in which each thread keeps a patch of P x P results in its registers. A number that is read from shared memory once is then used P times.
// A thread block of (T/P) x (T/P) threads makes T x T results and fetches D columns of A and D rows of B at a time. rows and cols: multiples of T; inner: a multiple of D.
#pragma once
template <int P, int T, int D> __global__ void matmul_patch(const float* A, const float* B, float* C, int rows, int inner, int cols) {
  __shared__ float a[D][T], b[D][T];                       // a is stored turned: a[k][row], so both are read along k
  const int side = T / P, me = threadIdx.x, r0 = me / side * P, c0 = me % side * P, row = blockIdx.y * T, col = blockIdx.x * T;
  float s[P][P] = {};
  for (int d = 0; d < inner; d += D) {
    // the threads share the fetching
    for (int i = me; i < T * D; i += side * side) { int k = i / T, j = i % T; b[k][j] = B[(size_t)(d + k) * cols + col + j]; }
    for (int i = me; i < T * D; i += side * side) { int j = i / D, k = i % D; a[k][j] = A[(size_t)(row + j) * inner + d + k]; }
    __syncthreads();
    #pragma unroll 8
    for (int k = 0; k < D; k++) {
      float x[P], y[P];
      #pragma unroll
      for (int i = 0; i < P; i++) { x[i] = a[k][r0 + i]; y[i] = b[k][c0 + i]; }          // 2 P reads
      #pragma unroll
      for (int i = 0; i < P; i++)
        #pragma unroll
        for (int j = 0; j < P; j++) s[i][j] = fmaf(x[i], y[j], s[i][j]);                 // P x P multiplications
    }
    __syncthreads();
  }
  for (int i = 0; i < P; i++) for (int j = 0; j < P; j++) C[(size_t)(row + r0 + i) * cols + col + c0 + j] = s[i][j];
}
