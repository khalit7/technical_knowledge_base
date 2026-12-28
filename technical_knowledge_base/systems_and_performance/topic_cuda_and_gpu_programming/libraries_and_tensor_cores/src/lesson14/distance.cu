// our fastest matmul beside cuBLAS: right, and how fast?
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cublas_v2.h>
#include <cuda_runtime.h>

#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

#define BLAS(call) \
  if (cublasStatus_t e = (call)) { \
    printf("%s: %s\n", #call, cublasGetStatusString(e)); \
    exit(1); \
  }

const int P = 8;          // each thread makes P x P results
const int T = 16 * P;     // so a thread block of 16 x 16 threads makes T x T results

// rows and cols must be multiples of T, inner a multiple of 32
__global__ void matmul_wide(const float* A, const float* B, float* C, int rows, int inner, int cols) {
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
    for (int j = 0; j < P; j++) C[(row + r + i) * cols + col + c + j] = sum[i][j];
}

const int n = 4096;                                   // rows, inner and cols
float *A, *B, *C, *cA, *cB, *cC;
cublasHandle_t handle;

void ours() {
  dim3 grid(n / T, n / T), block(16, 16);
  matmul_wide<<<grid, block>>>(cA, cB, cC, n, n, n);
  CHECK(cudaGetLastError());
}

void library() {
  float one = 1, zero = 0;
  BLAS(cublasSgemm(handle, CUBLAS_OP_N, CUBLAS_OP_N, n, n, n, &one, cB, n, cA, n, &zero, cC, n));
}

// time as in lesson 6, then 1,000 of the results against sums in 64 bit
void judge(const char* name, void launch()) {
  cudaEvent_t before, after;
  CHECK(cudaEventCreate(&before));
  CHECK(cudaEventCreate(&after));
  CHECK(cudaMemset(cC, 255, n * n * sizeof(float)));  // old results must not look right
  float ms[41];
  for (int k = 0; k < 41; k++) {                      // 20 launches to warm up, 21 that count
    CHECK(cudaEventRecord(before));
    launch();
    CHECK(cudaEventRecord(after));
    CHECK(cudaEventSynchronize(after));
    CHECK(cudaEventElapsedTime(&ms[k], before, after));
  }
  std::sort(ms + 20, ms + 41);
  CHECK(cudaMemcpy(C, cC, n * n * sizeof(float), cudaMemcpyDeviceToHost));
  int wrong = 0;
  for (int q = 0; q < 1000; q++) {
    int row = q * 331 % n, col = q * 577 % n;
    double right = 0;
    for (int k = 0; k < n; k++) right += (double)A[row * n + k] * B[k * n + col];
    if (!(fabs(C[row * n + col] - right) <= 0.001)) wrong++;
  }
  printf("%-8s %5.0f us, 1000 results checked, %d wrong\n", name, ms[30] * 1000, wrong);
}

int main() {
  A = new float[n * n];
  B = new float[n * n];
  C = new float[n * n];
  for (int i = 0; i < n * n; i++) A[i] = rand() % 2001 / 1000.0f - 1;    // between -1 and 1
  for (int i = 0; i < n * n; i++) B[i] = rand() % 2001 / 1000.0f - 1;
  CHECK(cudaMalloc(&cA, n * n * sizeof(float)));
  CHECK(cudaMalloc(&cB, n * n * sizeof(float)));
  CHECK(cudaMalloc(&cC, n * n * sizeof(float)));
  CHECK(cudaMemcpy(cA, A, n * n * sizeof(float), cudaMemcpyHostToDevice));
  CHECK(cudaMemcpy(cB, B, n * n * sizeof(float), cudaMemcpyHostToDevice));
  BLAS(cublasCreate(&handle));
  judge("ours", ours);
  judge("cuBLAS", library);
}
