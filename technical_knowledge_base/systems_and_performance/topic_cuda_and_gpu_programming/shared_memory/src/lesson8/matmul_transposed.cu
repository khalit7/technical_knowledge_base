#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>

#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

const int W = 32;   // numbers in each row of the array b; 33 cures the bank conflict

// A times B transposed: b is fetched as it lies in memory, and read by columns
// rows, inner and cols must be multiples of 32
__global__ void matmul_transposed(const float* A, const float* B, float* C, int rows, int inner, int cols) {
  __shared__ float a[32][32], b[32][W];
  int r = threadIdx.y, c = threadIdx.x;
  int row = blockIdx.y * 32 + r;
  int col = blockIdx.x * 32 + c;
  float sum = 0;
  for (int first = 0; first < inner; first += 32) {
    a[r][c] = A[row * inner + first + c];
    b[r][c] = B[(blockIdx.x * 32 + r) * inner + first + c];
    __syncthreads();
    for (int k = 0; k < 32; k++) sum += a[r][k] * b[c][k];
    __syncthreads();
  }
  C[row * cols + col] = sum;
}

int main() {
  const int rows = 512, inner = 1024, cols = 256;
  static float A[rows * inner], B[inner * cols], C[rows * cols], right[rows * cols];
  for (int i = 0; i < rows * inner; i++) A[i] = i * 7 % 23 - 11;
  for (int i = 0; i < inner * cols; i++) B[i] = i * 5 % 19 - 9;

  float *cA, *cB, *cC;
  CHECK(cudaMalloc(&cA, sizeof(A)));
  CHECK(cudaMalloc(&cB, sizeof(B)));
  CHECK(cudaMalloc(&cC, sizeof(C)));
  CHECK(cudaMemcpy(cA, A, sizeof(A), cudaMemcpyHostToDevice));
  CHECK(cudaMemcpy(cB, B, sizeof(B), cudaMemcpyHostToDevice));
  dim3 grid(cols / 32, rows / 32), block(32, 32);
  matmul_transposed<<<grid, block>>>(cA, cB, cC, rows, inner, cols);
  CHECK(cudaGetLastError());
  CHECK(cudaMemcpy(C, cC, sizeof(C), cudaMemcpyDeviceToHost));

  // the same on the processor, one number after the other
  for (int r = 0; r < rows; r++)
    for (int c = 0; c < cols; c++)
      for (int k = 0; k < inner; k++)
        right[r * cols + c] += A[r * inner + k] * B[c * inner + k];
  int wrong = 0;
  for (int i = 0; i < rows * cols; i++) wrong += C[i] != right[i];
  printf("%d results, %d wrong\n", rows * cols, wrong);
  CHECK(cudaFree(cA));
  CHECK(cudaFree(cB));
  CHECK(cudaFree(cC));
}
