// Variants of the page's kernels for measure.cu and exact.cu; T: the side of a tile, W: numbers in each row of the array b.
#pragma once
// matmul_tiled with another tile
template <int T> __global__ void tiled(const float* A, const float* B, float* C, int rows, int inner, int cols) {
  __shared__ float a[T][T], b[T][T]; int r = threadIdx.y, c = threadIdx.x, row = blockIdx.y * T + r, col = blockIdx.x * T + c; float sum = 0;
  for (int first = 0; first < inner; first += T) {
    a[r][c] = A[row * inner + first + c]; b[r][c] = B[(first + r) * cols + col];
    __syncthreads();
    for (int k = 0; k < T; k++) sum += a[r][k] * b[k][c];
    __syncthreads();
  }
  C[row * cols + col] = sum;
}
// matmul_transposed with another tile
template <int T, int W> __global__ void turned_b(const float* A, const float* B, float* C, int rows, int inner, int cols) {
  __shared__ float a[T][T], b[T][W]; int r = threadIdx.y, c = threadIdx.x, row = blockIdx.y * T + r, col = blockIdx.x * T + c; float sum = 0;
  for (int first = 0; first < inner; first += T) {
    a[r][c] = A[row * inner + first + c]; b[r][c] = B[(blockIdx.x * T + r) * inner + first + c];
    __syncthreads();
    for (int k = 0; k < T; k++) sum += a[r][k] * b[c][k];
    __syncthreads();
  }
  C[row * cols + col] = sum;
}
// the second cure: b is turned when it is stored, one conflict for each tile instead of T
template <int T> __global__ void turned_store(const float* A, const float* B, float* C, int rows, int inner, int cols) {
  __shared__ float a[T][T], b[T][T]; int r = threadIdx.y, c = threadIdx.x, row = blockIdx.y * T + r, col = blockIdx.x * T + c; float sum = 0;
  for (int first = 0; first < inner; first += T) {
    a[r][c] = A[row * inner + first + c]; b[c][r] = B[(blockIdx.x * T + r) * inner + first + c];
    __syncthreads();
    for (int k = 0; k < T; k++) sum += a[r][k] * b[k][c];
    __syncthreads();
  }
  C[row * cols + col] = sum;
}
// the third cure: the columns of each row are shuffled, number (r, c) lies in column c ^ r
__global__ void turned_xor(const float* A, const float* B, float* C, int rows, int inner, int cols) {
  __shared__ float a[32][32], b[32][32]; int r = threadIdx.y, c = threadIdx.x, row = blockIdx.y * 32 + r, col = blockIdx.x * 32 + c; float sum = 0;
  for (int first = 0; first < inner; first += 32) {
    a[r][c] = A[row * inner + first + c]; b[r][c ^ r] = B[(blockIdx.x * 32 + r) * inner + first + c];
    __syncthreads();
    for (int k = 0; k < 32; k++) sum += a[r][k] * b[c][k ^ c];
    __syncthreads();
  }
  C[row * cols + col] = sum;
}
// matmul_tiled for sizes that are no multiple of 16: 0 in every place beside the matrices
__global__ void tiled_any(const float* A, const float* B, float* C, int rows, int inner, int cols) {
  __shared__ float a[16][16], b[16][16]; int r = threadIdx.y, c = threadIdx.x, row = blockIdx.y * 16 + r, col = blockIdx.x * 16 + c; float sum = 0;
  for (int first = 0; first < inner; first += 16) {
    a[r][c] = row < rows && first + c < inner ? A[row * inner + first + c] : 0;
    b[r][c] = first + r < inner && col < cols ? B[(first + r) * cols + col] : 0;
    __syncthreads();
    for (int k = 0; k < 16; k++) sum += a[r][k] * b[k][c];
    __syncthreads();
  }
  if (row < rows && col < cols) C[row * cols + col] = sum;
}
// WRONG on purpose: one of the two barriers is missing
template <int LEFT> __global__ void one_barrier(const float* A, const float* B, float* C, int rows, int inner, int cols) {
  __shared__ float a[16][16], b[16][16]; int r = threadIdx.y, c = threadIdx.x, row = blockIdx.y * 16 + r, col = blockIdx.x * 16 + c; float sum = 0;
  for (int first = 0; first < inner; first += 16) {
    a[r][c] = A[row * inner + first + c]; b[r][c] = B[(first + r) * cols + col];
    if (LEFT & 1) __syncthreads();
    for (int k = 0; k < 16; k++) sum += a[r][k] * b[k][c];
    if (LEFT & 2) __syncthreads();
  }
  C[row * cols + col] = sum;
}
