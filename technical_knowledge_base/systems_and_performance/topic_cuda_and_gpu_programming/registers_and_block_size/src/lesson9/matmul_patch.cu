#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>

#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

const int P = 8;          // each thread makes P x P results
const int T = 16 * P;     // so a thread block of 16 x 16 threads makes T x T results

// rows and cols must be multiples of T, inner a multiple of 32
__global__ void matmul_patch(const float* A, const float* B, float* C, int rows, int inner, int cols) {
  __shared__ float a[32][T], b[32][T];                // a is stored transposed
  int me = threadIdx.y * 16 + threadIdx.x;
  int row = blockIdx.y * T, col = blockIdx.x * T;     // the first result of my thread block
  int r = threadIdx.y * P, c = threadIdx.x * P;       // my first result in it
  float sum[P][P] = {};                               // my running sums: P x P registers
  for (int first = 0; first < inner; first += 32) {
    for (int i = me; i < 32 * T; i += 256) {          // the 256 threads share the fetching
      a[i % 32][i / 32] = A[(row + i / 32) * inner + first + i % 32];
      b[i / T][i % T] = B[(first + i / T) * cols + col + i % T];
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
    for (int j = 0; j < P; j++) C[(row + r + i) * cols + col + c + j] = sum[i][j];
}

int main() {
  const int n = 4096;                                 // rows, inner and cols
  float *A = new float[n * n], *B = new float[n * n], *C = new float[n * n];
  for (int i = 0; i < n * n; i++) A[i] = i * 7LL % 23 - 11;
  for (int i = 0; i < n * n; i++) B[i] = i * 5LL % 19 - 9;
  float *cA, *cB, *cC;
  CHECK(cudaMalloc(&cA, n * n * sizeof(float)));
  CHECK(cudaMalloc(&cB, n * n * sizeof(float)));
  CHECK(cudaMalloc(&cC, n * n * sizeof(float)));
  CHECK(cudaMemcpy(cA, A, n * n * sizeof(float), cudaMemcpyHostToDevice));
  CHECK(cudaMemcpy(cB, B, n * n * sizeof(float), cudaMemcpyHostToDevice));
  CHECK(cudaMemset(cC, 255, n * n * sizeof(float)));
  cudaEvent_t a, b;
  CHECK(cudaEventCreate(&a));
  CHECK(cudaEventCreate(&b));

  dim3 grid(n / T, n / T), block(16, 16);
  float ms[41];
  for (int k = 0; k < 41; k++) {                      // 20 launches to warm up, 21 that count
    CHECK(cudaEventRecord(a));
    matmul_patch<<<grid, block>>>(cA, cB, cC, n, n, n);
    CHECK(cudaGetLastError());
    CHECK(cudaEventRecord(b));
    CHECK(cudaEventSynchronize(b));
    CHECK(cudaEventElapsedTime(&ms[k], a, b));
  }
  std::sort(ms + 20, ms + 41);
  CHECK(cudaMemcpy(C, cC, n * n * sizeof(float), cudaMemcpyDeviceToHost));

  int wrong = 0;                                      // 1,000 of the results, spread over C
  for (int q = 0; q < 1000; q++) {
    int row = q * 331 % n, col = q * 577 % n;
    float right = 0;
    for (int k = 0; k < n; k++) right += A[row * n + k] * B[k * n + col];
    if (!(C[row * n + col] == right)) wrong++;
  }
  printf("%.0f us, 1000 results checked, %d wrong\n", ms[30] * 1000, wrong);
  CHECK(cudaFree(cA));
  CHECK(cudaFree(cB));
  CHECK(cudaFree(cC));
  delete[] A;
  delete[] B;
  delete[] C;
}
