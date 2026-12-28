// one small matmul by cuBLAS, called in three ways
#include <cstdio>
#include <cstdlib>
#include <cublas_v2.h>
#include <cuda_runtime.h>

#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

// the same for cuBLAS, which has error numbers of its own
#define BLAS(call) \
  if (cublasStatus_t e = (call)) { \
    printf("%s: %s\n", #call, cublasGetStatusString(e)); \
    exit(1); \
  }

const int rows = 2, inner = 3, cols = 4;
float* cC;

void show(const char* what) {
  float C[rows * cols];
  CHECK(cudaMemcpy(C, cC, sizeof(C), cudaMemcpyDeviceToHost));
  printf("%-15s", what);
  for (int i = 0; i < rows * cols; i++) printf("%s%3.0f", i == cols ? " |" : "", C[i]);
  printf("\n");
}

int main() {
  float A[] = {1, 2, 3,                       // 2 rows of 3
               4, 5, 6};
  float B[] = {1, 0, 2, 1,                    // 3 rows of 4
               0, 1, 1, 3,
               2, 1, 0, 1};
  float wide[] = {1, 2, 3, 9, 9,              // A as the left part of a larger table
                  4, 5, 6, 9, 9};
  float *cA, *cB, *cwide, one = 1, zero = 0;
  CHECK(cudaMalloc(&cA, sizeof(A)));
  CHECK(cudaMalloc(&cB, sizeof(B)));
  CHECK(cudaMalloc(&cwide, sizeof(wide)));
  CHECK(cudaMalloc(&cC, rows * cols * sizeof(float)));
  CHECK(cudaMemcpy(cA, A, sizeof(A), cudaMemcpyHostToDevice));
  CHECK(cudaMemcpy(cB, B, sizeof(B), cudaMemcpyHostToDevice));
  CHECK(cudaMemcpy(cwide, wide, sizeof(wide), cudaMemcpyHostToDevice));

  cublasHandle_t handle;
  BLAS(cublasCreate(&handle));
  cublasOperation_t N = CUBLAS_OP_N;

  // wrong: as one would write it for A @ B
  BLAS(cublasSgemm(handle, N, N, rows, cols, inner, &one, cA, rows, cB, inner, &zero, cC, rows));
  show("A first, wrong:");

  // right for matrices that lie row after row: B first, rows and cols exchanged
  BLAS(cublasSgemm(handle, N, N, cols, rows, inner, &one, cB, cols, cA, inner, &zero, cC, cols));
  show("B first, right:");

  // right for the left part of a table with 5 numbers in each row
  BLAS(cublasSgemm(handle, N, N, cols, rows, inner, &one, cB, cols, cwide, 5, &zero, cC, cols));
  show("a part, right:");

  BLAS(cublasDestroy(handle));
  CHECK(cudaFree(cA));
  CHECK(cudaFree(cB));
  CHECK(cudaFree(cwide));
  CHECK(cudaFree(cC));
}
