// the plain kernel in thread blocks of 16 x 16, with three sizes of A and B; each size is launched once. For the profiler: how many bytes does device memory send?
#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>
#define CHECK(call) if (cudaError_t e = (call)) { printf("%s: %s\n", #call, cudaGetErrorString(e)); exit(1); }

__global__ void matmul(const float* A, const float* B, float* C, int rows, int inner, int cols) {
  int row = blockIdx.y * 16 + threadIdx.y, col = blockIdx.x * 16 + threadIdx.x;
  float sum = 0;
  for (int k = 0; k < inner; k++) sum += A[row * inner + k] * B[k * cols + col];
  C[row * cols + col] = sum;
}

int main() {
  const int sizes[3][3] = {{4096, 4096, 4096}, {8192, 4096, 4096}, {4096, 4096, 8192}};
  const size_t most = 8192ul * 4096 * sizeof(float);
  float *A, *B, *C;
  CHECK(cudaMalloc(&A, most)); CHECK(cudaMalloc(&B, most)); CHECK(cudaMalloc(&C, most));
  CHECK(cudaMemset(A, 0, most)); CHECK(cudaMemset(B, 0, most));
  for (auto& s : sizes) {
    matmul<<<dim3(s[2] / 16, s[0] / 16), dim3(16, 16)>>>(A, B, C, s[0], s[1], s[2]);
    CHECK(cudaGetLastError()); CHECK(cudaDeviceSynchronize());
    printf("size | %d x %d x %d\n", s[0], s[1], s[2]);
  }
}
