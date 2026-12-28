// Section 8: many small products in one launch; our matmul alone and with bias and GELU joined to it. A library for own.py.
#include <cuda_runtime.h>

// one thread makes one product of 4 x 4 numbers; float4 is four numbers side by side, one row
__global__ void small_products(const float4* A, const float4* B, float4* C, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i >= n) return;
  float4 b0 = B[i * 4], b1 = B[i * 4 + 1], b2 = B[i * 4 + 2], b3 = B[i * 4 + 3];
  for (int r = 0; r < 4; r++) {
    float4 a = A[i * 4 + r], c;
    c.x = a.x * b0.x + a.y * b1.x + a.z * b2.x + a.w * b3.x;
    c.y = a.x * b0.y + a.y * b1.y + a.z * b2.y + a.w * b3.y;
    c.z = a.x * b0.z + a.y * b1.z + a.z * b2.z + a.w * b3.z;
    c.w = a.x * b0.w + a.y * b1.w + a.z * b2.w + a.w * b3.w;
    C[i * 4 + r] = c;
  }
}

const int P = 8;          // each thread makes P x P results
const int T = 16 * P;     // so a thread block of 16 x 16 threads makes T x T results

// rows and cols must be multiples of T, inner a multiple of 32
template <bool TAIL> __global__ void matmul_wide(const float* A, const float* B, const float* bias, float* C, int rows, int inner, int cols) {
  __shared__ __align__(16) float a[32][T], b[32][T];  // a is stored transposed
  int me = threadIdx.y * 16 + threadIdx.x;
  int row = blockIdx.y * T, col = blockIdx.x * T;     // the first result of my thread block
  int r = threadIdx.y * P, c = threadIdx.x * P;       // my first result in it
  float sum[P][P] = {};                               // my running sums: P x P registers
  for (int first = 0; first < inner; first += 32) {
    for (int i = me * 4; i < 32 * T; i += 1024) {     // the 256 threads share the fetching, four numbers each time
      float4 p = *(const float4*)&A[(row + i / 32) * inner + first + i % 32];
      a[i % 32][i / 32] = p.x;
      a[i % 32 + 1][i / 32] = p.y;
      a[i % 32 + 2][i / 32] = p.z;
      a[i % 32 + 3][i / 32] = p.w;
      *(float4*)&b[i / T][i % T] = *(const float4*)&B[(first + i / T) * cols + col + i % T];
    }
    __syncthreads();
    for (int k = 0; k < 32; k++) {
      #pragma unroll
      for (int i = 0; i < P; i++)
        #pragma unroll
        for (int j = 0; j < P; j++) sum[i][j] += a[k][r + i] * b[k][c + j];
    }
    __syncthreads();
  }
  for (int i = 0; i < P; i++)
    for (int j = 0; j < P; j++) {
      float v = sum[i][j];
      if (TAIL) {
        v += bias[col + c + j];
        v = 0.5f * v * (1 + erff(v * 0.70710678f));
      }
      C[(row + r + i) * cols + col + c + j] = v;
    }
}

extern "C" int run_small(const float* A, const float* B, float* C, int n) { small_products<<<(n + 255) / 256, 256>>>((const float4*)A, (const float4*)B, (float4*)C, n); return cudaGetLastError(); }
extern "C" int run_wide(const float* A, const float* B, const float* bias, float* C, int rows, int inner, int cols, int tail) {
  dim3 grid(cols / T, rows / T), block(16, 16);
  if (tail) matmul_wide<true><<<grid, block>>>(A, B, bias, C, rows, inner, cols); else matmul_wide<false><<<grid, block>>>(A, B, bias, C, rows, inner, cols);
  return cudaGetLastError(); }
