#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>

#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

// a thread block makes 16 x 16 results from tiles of 16 x 16 numbers
// rows, inner and cols must be multiples of 16
__global__ void matmul_tiled(const float* A, const float* B, float* C, int rows, int inner, int cols) {
  __shared__ float a[16][16], b[16][16];
  int r = threadIdx.y, c = threadIdx.x;
  int row = blockIdx.y * 16 + r;
  int col = blockIdx.x * 16 + c;
  float sum = 0;
  for (int first = 0; first < inner; first += 16) {
    a[r][c] = A[row * inner + first + c];   // here c is a step of k
    b[r][c] = B[(first + r) * cols + col];  // here r is a step of k
    __syncthreads();
    for (int k = 0; k < 16; k++) sum += a[r][k] * b[k][c];
    __syncthreads();
  }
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
  dim3 grid(cols / 16, rows / 16), block(16, 16);
  matmul_tiled<<<grid, block>>>(cA, cB, cC, rows, inner, cols);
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
