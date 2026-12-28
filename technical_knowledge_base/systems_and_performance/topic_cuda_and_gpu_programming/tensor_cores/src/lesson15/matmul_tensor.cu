// the large matmul in bfloat16 on tensor cores: our kernel, the same with the next tiles fetched early, and cuBLAS
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cublas_v2.h>
#include <cuda_bf16.h>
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

typedef __nv_bfloat16 bf16;

// C += A @ B, for A 16 x 16, B 16 x 8, C 16 x 8. All 32 lanes of a warp call it together.
__device__ void tensor_core(float* c, const unsigned* a, const unsigned* b) {
  asm volatile(
      "mma.sync.aligned.m16n8k16.row.col.f32.bf16.bf16.f32 "
      "{%0, %1, %2, %3}, {%4, %5, %6, %7}, {%8, %9}, {%0, %1, %2, %3};"
      : "+f"(c[0]), "+f"(c[1]), "+f"(c[2]), "+f"(c[3])
      : "r"(a[0]), "r"(a[1]), "r"(a[2]), "r"(a[3]), "r"(b[0]), "r"(b[1]));
}

// every lane gives the address of 8 numbers in shared memory, and gets 4 pairs, dealt out for A
__device__ void deal_rows(unsigned* out, const bf16* from) {
  asm volatile(
      "ldmatrix.sync.aligned.m8n8.x4.shared.b16 {%0, %1, %2, %3}, [%4];"
      : "=r"(out[0]), "=r"(out[1]), "=r"(out[2]), "=r"(out[3])
      : "l"(__cvta_generic_to_shared(from)));
}

// the same with rows and columns exchanged, for B
__device__ void deal_columns(unsigned* out, const bf16* from) {
  asm volatile(
      "ldmatrix.sync.aligned.m8n8.x4.trans.shared.b16 {%0, %1, %2, %3}, [%4];"
      : "=r"(out[0]), "=r"(out[1]), "=r"(out[2]), "=r"(out[3])
      : "l"(__cvta_generic_to_shared(from)));
}

const int T = 128;               // a thread block of 128 threads makes T x T results

// rows and cols must be multiples of 128, inner of 16
__global__ void matmul_tensor(const bf16* A, const bf16* B, float* C, int rows, int inner, int cols) {
  __shared__ __align__(16) bf16 a[T][16], b[16][T];
  int me = threadIdx.x, warp = me / 32, lane = me % 32;
  int row = blockIdx.y * T, col = blockIdx.x * T;       // the first result of my thread block
  int r = warp / 2 * 64, c = warp % 2 * 64;             // the first result of my warp in it
  float sum[4][8][4] = {};                              // 4 x 8 products, my 4 numbers of each
  for (int first = 0; first < inner; first += 16) {
    float4 got_a[2], got_b[2];                          // fetch: 8 numbers with one read, four reads
    for (int j = 0; j < 2; j++) {
      int i = me * 8 + j * 1024;
      got_a[j] = *(const float4*)&A[(row + i / 16) * inner + first + i % 16];
      got_b[j] = *(const float4*)&B[(first + i / T) * cols + col + i % T];
    }
    for (int j = 0; j < 2; j++) {                       // then into the tiles
      int i = me * 8 + j * 1024;
      *(float4*)&a[i / 16][i % 16] = got_a[j];
      *(float4*)&b[i / T][i % T] = got_b[j];
    }
    __syncthreads();
    unsigned x[4][4], y[4][4];
    for (int m = 0; m < 4; m++) deal_rows(x[m], &a[r + m * 16 + lane % 16][lane / 16 * 8]);
    for (int n = 0; n < 4; n++) deal_columns(y[n], &b[lane % 16][c + n * 16 + lane / 16 * 8]);
    #pragma unroll
    for (int m = 0; m < 4; m++)
      #pragma unroll
      for (int n = 0; n < 8; n++) tensor_core(sum[m][n], x[m], &y[n / 2][n % 2 * 2]);
    __syncthreads();
  }
  int g = lane / 4, p = lane % 4 * 2;
  for (int m = 0; m < 4; m++)
    for (int n = 0; n < 8; n++)
      for (int i = 0; i < 4; i++)
        C[(row + r + m * 16 + g + i / 2 * 8) * cols + col + c + n * 8 + p + i % 2] = sum[m][n][i];
}

// the same, but the next tiles are on their way while the tensor cores work
__global__ void matmul_early(const bf16* A, const bf16* B, float* C, int rows, int inner, int cols) {
  __shared__ __align__(16) bf16 a[T][16], b[16][T];
  int me = threadIdx.x, warp = me / 32, lane = me % 32;
  int row = blockIdx.y * T, col = blockIdx.x * T;
  int r = warp / 2 * 64, c = warp % 2 * 64;
  float sum[4][8][4] = {};
  float4 next_a[2], next_b[2];                          // my share of the next tiles, in registers
  for (int first = -16; first < inner; first += 16) {   // the turn with -16 only fetches
    if (first >= 0) {
      for (int j = 0; j < 2; j++) {
        int i = me * 8 + j * 1024;
        *(float4*)&a[i / 16][i % 16] = next_a[j];
        *(float4*)&b[i / T][i % T] = next_b[j];
      }
      __syncthreads();
    }
    if (first + 16 < inner)                             // ask for the next ones, do not use them yet
      for (int j = 0; j < 2; j++) {
        int i = me * 8 + j * 1024;
        next_a[j] = *(const float4*)&A[(row + i / 16) * inner + first + 16 + i % 16];
        next_b[j] = *(const float4*)&B[(first + 16 + i / T) * cols + col + i % T];
      }
    if (first >= 0) {
      unsigned x[4][4], y[4][4];
      for (int m = 0; m < 4; m++) deal_rows(x[m], &a[r + m * 16 + lane % 16][lane / 16 * 8]);
      for (int n = 0; n < 4; n++) deal_columns(y[n], &b[lane % 16][c + n * 16 + lane / 16 * 8]);
      #pragma unroll
      for (int m = 0; m < 4; m++)
        #pragma unroll
        for (int n = 0; n < 8; n++) tensor_core(sum[m][n], x[m], &y[n / 2][n % 2 * 2]);
      __syncthreads();
    }
  }
  int g = lane / 4, p = lane % 4 * 2;
  for (int m = 0; m < 4; m++)
    for (int n = 0; n < 8; n++)
      for (int i = 0; i < 4; i++)
        C[(row + r + m * 16 + g + i / 2 * 8) * cols + col + c + n * 8 + p + i % 2] = sum[m][n][i];
}

const int n = 4096;                                     // rows, inner and cols
bf16 *A, *B, *cA, *cB;
float *C, *cC;
cublasHandle_t handle;

void ours() {
  matmul_tensor<<<dim3(n / T, n / T), 128>>>(cA, cB, cC, n, n, n);
  CHECK(cudaGetLastError());
}

void early() {
  matmul_early<<<dim3(n / T, n / T), 128>>>(cA, cB, cC, n, n, n);
  CHECK(cudaGetLastError());
}

void library() {                                        // 16 bits in, sums and results in 32 bits
  float one = 1, zero = 0;
  BLAS(cublasGemmEx(handle, CUBLAS_OP_N, CUBLAS_OP_N, n, n, n, &one, cB, CUDA_R_16BF, n, cA, CUDA_R_16BF, n,
                    &zero, cC, CUDA_R_32F, n, CUBLAS_COMPUTE_32F, CUBLAS_GEMM_DEFAULT_TENSOR_OP));
}

// time as in lesson 6, then 1,000 of the results against sums in 64 bits
void judge(const char* name, void launch()) {
  cudaEvent_t before, after;
  CHECK(cudaEventCreate(&before));
  CHECK(cudaEventCreate(&after));
  CHECK(cudaMemset(cC, 255, n * n * sizeof(float)));    // old results must not look right
  float ms[41];
  for (int k = 0; k < 41; k++) {                        // 20 launches to warm up, 21 that count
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
    for (int k = 0; k < n; k++) right += (double)__bfloat162float(A[row * n + k]) * __bfloat162float(B[k * n + col]);
    if (!(fabs(C[row * n + col] - right) <= 0.001)) wrong++;
  }
  printf("%-14s %4.0f us, 1000 results checked, %d wrong\n", name, ms[30] * 1000, wrong);
}

int main() {
  A = new bf16[n * n];
  B = new bf16[n * n];
  C = new float[n * n];
  for (int i = 0; i < n * n; i++) A[i] = __float2bfloat16(rand() % 2001 / 1000.0f - 1);    // between -1 and 1
  for (int i = 0; i < n * n; i++) B[i] = __float2bfloat16(rand() % 2001 / 1000.0f - 1);
  CHECK(cudaMalloc(&cA, n * n * sizeof(bf16)));
  CHECK(cudaMalloc(&cB, n * n * sizeof(bf16)));
  CHECK(cudaMalloc(&cC, n * n * sizeof(float)));
  CHECK(cudaMemcpy(cA, A, n * n * sizeof(bf16), cudaMemcpyHostToDevice));
  CHECK(cudaMemcpy(cB, B, n * n * sizeof(bf16), cudaMemcpyHostToDevice));
  BLAS(cublasCreate(&handle));
  judge("matmul_tensor", ours);
  judge("matmul_early", early);
  judge("cuBLAS", library);
}
