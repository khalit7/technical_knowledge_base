#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>

#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

// one thread makes one result: row of A times column of B
__global__ void matmul(const float* A, const float* B, float* C, int rows, int inner, int cols) {
  int row = blockIdx.y * blockDim.y + threadIdx.y;
  int col = blockIdx.x * blockDim.x + threadIdx.x;
  if (row >= rows || col >= cols) return;
  float sum = 0;
  for (int k = 0; k < inner; k++)
    sum += A[row * inner + k] * B[k * cols + col];
  C[row * cols + col] = sum;
}

int main() {
  const int rows = 512, inner = 256, cols = 1024;
  static float A[rows * inner], B[inner * cols], C[rows * cols], right[rows * cols];
  for (int i = 0; i < rows * inner; i++) A[i] = i * 7 % 23 - 11;
  for (int i = 0; i < inner * cols; i++) B[i] = i * 5 % 19 - 9;

  float *cA, *cB, *cC;
  CHECK(cudaMalloc(&cA, sizeof(A)));
  CHECK(cudaMalloc(&cB, sizeof(B)));
  CHECK(cudaMalloc(&cC, sizeof(C)));
  CHECK(cudaMemcpy(cA, A, sizeof(A), cudaMemcpyHostToDevice));
  CHECK(cudaMemcpy(cB, B, sizeof(B), cudaMemcpyHostToDevice));
  dim3 grid((cols + 15) / 16, (rows + 15) / 16), block(16, 16);
  matmul<<<grid, block>>>(cA, cB, cC, rows, inner, cols);
  CHECK(cudaGetLastError());
  CHECK(cudaMemcpy(C, cC, sizeof(C), cudaMemcpyDeviceToHost));

  // the same on the processor, one number after the other
  for (int r = 0; r < rows; r++)
    for (int k = 0; k < inner; k++)
      for (int c = 0; c < cols; c++)
        right[r * cols + c] += A[r * inner + k] * B[k * cols + c];
  int wrong = 0;
  for (int i = 0; i < rows * cols; i++) wrong += C[i] != right[i];
  printf("%d results, %d wrong\n", rows * cols, wrong);
  CHECK(cudaFree(cA));
  CHECK(cudaFree(cB));
  CHECK(cudaFree(cC));
}
