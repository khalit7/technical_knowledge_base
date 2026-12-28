// causal attention in four kernels, with the whole table in the card's memory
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
const int heads = 32, places = 4096, n = heads * places * 64;
const int rows = heads * places;                        // the table: rows x places scores

// one thread block for each row: write minus infinity where the key comes after the query
__global__ void hide(float* scores) {
  size_t row = blockIdx.x;
  int query = row % places;
  for (int key = query + 1 + threadIdx.x; key < places; key += blockDim.x) scores[row * places + key] = -INFINITY;
}

// lesson 12's softmax: a warp for each row, every lane holds 128 of its 4,096 scores
__global__ void softmax(const float* scores, bf16* shares) {
  int lane = threadIdx.x % 32;
  size_t row = blockIdx.x * 4 + threadIdx.x / 32;
  scores += row * places;
  shares += row * places;
  float mine[places / 32], most = -INFINITY, sum = 0;
  #pragma unroll
  for (int i = 0; i < places / 32; i++) {
    mine[i] = scores[lane + i * 32];
    most = fmaxf(most, mine[i]);
  }
  for (int d = 16; d > 0; d /= 2) most = fmaxf(most, __shfl_xor_sync(0xffffffff, most, d));
  #pragma unroll
  for (int i = 0; i < places / 32; i++) {
    mine[i] = expf(mine[i] - most);
    sum += mine[i];
  }
  for (int d = 16; d > 0; d /= 2) sum += __shfl_xor_sync(0xffffffff, sum, d);
  #pragma unroll
  for (int i = 0; i < places / 32; i++) shares[lane + i * 32] = __float2bfloat16(mine[i] / sum);
}

bf16 *data[3], *cards[3], *shares;                      // data: Q, K, V here; cards: the same on the card
float *scores, *card_out;
cublasHandle_t handle;

// two matmuls for all heads at once. cuBLAS reads memory by columns, so B comes first (lesson 14)
void make_scores() {                                    // Q @ K, divided by 8
  float eighth = 1.0f / 8, zero = 0;
  BLAS(cublasGemmStridedBatchedEx(handle, CUBLAS_OP_T, CUBLAS_OP_N, places, places, 64, &eighth,
      cards[1], CUDA_R_16BF, 64, places * 64, cards[0], CUDA_R_16BF, 64, places * 64, &zero,
      scores, CUDA_R_32F, places, places * places, heads, CUBLAS_COMPUTE_32F, CUBLAS_GEMM_DEFAULT_TENSOR_OP));
}

void hide_later() { hide<<<rows, 256>>>(scores); }

void make_shares() { softmax<<<rows / 4, 128>>>(scores, shares); }

void mix_values() {                                     // shares @ V
  float one = 1, zero = 0;
  BLAS(cublasGemmStridedBatchedEx(handle, CUBLAS_OP_N, CUBLAS_OP_N, 64, places, places, &one,
      cards[2], CUDA_R_16BF, 64, places * 64, shares, CUDA_R_16BF, places, places * places, &zero,
      card_out, CUDA_R_32F, 64, places * 64, heads, CUBLAS_COMPUTE_32F, CUBLAS_GEMM_DEFAULT_TENSOR_OP));
}

// time between two marks in the queue: 41 rounds of all four kernels, 20 to warm up and 21 that count
void time_all() {
  const char* name[5] = {"scores = Q @ K / 8", "hide later places", "shares = softmax", "out = shares @ V", "all four"};
  cudaEvent_t mark[5];
  float ms[5][41];
  for (int i = 0; i < 5; i++) CHECK(cudaEventCreate(&mark[i]));
  for (int round = 0; round < 41; round++) {
    CHECK(cudaEventRecord(mark[0]));
    make_scores();
    CHECK(cudaEventRecord(mark[1]));
    hide_later();
    CHECK(cudaEventRecord(mark[2]));
    make_shares();
    CHECK(cudaEventRecord(mark[3]));
    mix_values();
    CHECK(cudaGetLastError());
    CHECK(cudaEventRecord(mark[4]));
    CHECK(cudaEventSynchronize(mark[4]));
    for (int i = 0; i < 4; i++) CHECK(cudaEventElapsedTime(&ms[i][round], mark[i], mark[i + 1]));
    CHECK(cudaEventElapsedTime(&ms[4][round], mark[0], mark[4]));
  }
  for (int i = 0; i < 5; i++) {
    std::sort(ms[i] + 20, ms[i] + 41);
    printf("%-20s %5.0f us\n", name[i], ms[i][30] * 1000);
  }
}

// one result, worked out in 64 bits: number c of query row in head h
double right_result(const bf16* Q, const bf16* K, const bf16* V, int h, int row, int c) {
  static double score[places];
  int head = h * places * 64;
  double most = -INFINITY, sum = 0, mix = 0;
  for (int key = 0; key <= row; key++) {
    score[key] = 0;
    for (int i = 0; i < 64; i++)
      score[key] += (double)__bfloat162float(Q[head + row * 64 + i]) * __bfloat162float(K[head + key * 64 + i]) / 8;
    most = fmax(most, score[key]);
  }
  for (int key = 0; key <= row; key++) {
    double w = exp(score[key] - most);
    sum += w;
    mix += w * __bfloat162float(V[head + key * 64 + c]);
  }
  return mix / sum;
}

int main() {
  for (int t = 0; t < 3; t++) {
    data[t] = new bf16[n];
    for (int i = 0; i < n; i++) data[t][i] = __float2bfloat16(rand() % 4001 / 1000.0f - 2);   // -2 to 2
    CHECK(cudaMalloc(&cards[t], n * sizeof(bf16)));
    CHECK(cudaMemcpy(cards[t], data[t], n * sizeof(bf16), cudaMemcpyHostToDevice));
  }
  size_t table = (size_t)rows * places;                 // 536,870,912 numbers
  CHECK(cudaMalloc(&scores, table * sizeof(float)));
  CHECK(cudaMalloc(&shares, table * sizeof(bf16)));
  CHECK(cudaMalloc(&card_out, n * sizeof(float)));
  BLAS(cublasCreate(&handle));
  time_all();
  float* out = new float[n];
  CHECK(cudaMemcpy(out, card_out, n * sizeof(float), cudaMemcpyDeviceToHost));
  int wrong = 0;
  double largest = 0;
  for (int t = 0; t < 1000; t++) {                      // 1,000 results, spread over heads, queries and columns
    int h = t % heads, row = t * 331 % places, c = t * 7 % 64;
    double off = fabs(out[(h * places + row) * 64 + c] - right_result(data[0], data[1], data[2], h, row, c));
    if (!(off <= 0.02)) wrong++;
    largest = fmax(largest, off);
  }
  printf("1000 results checked, %d wrong, largest difference %.4f\n", wrong, largest);
}
