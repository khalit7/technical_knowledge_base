// causal attention without its table: one kernel, tensor cores, bfloat16 in, float32 out
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cuda_bf16.h>
#include <cuda_runtime.h>

#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

typedef __nv_bfloat16 bf16;

// C += A @ B, for A 16 x 16, B 16 x 8, C 16 x 8. All 32 lanes of a warp call it together (lesson 15).
__device__ void tensor_core(float* c, const unsigned* a, const unsigned* b) {
  asm volatile(
      "mma.sync.aligned.m16n8k16.row.col.f32.bf16.bf16.f32 "
      "{%0, %1, %2, %3}, {%4, %5, %6, %7}, {%8, %9}, {%0, %1, %2, %3};"
      : "+f"(c[0]), "+f"(c[1]), "+f"(c[2]), "+f"(c[3])
      : "r"(a[0]), "r"(a[1]), "r"(a[2]), "r"(a[3]), "r"(b[0]), "r"(b[1]));
}

// every lane names 8 neighbours in shared memory and gets 4 pairs (lesson 15)
__device__ void deal_rows(unsigned* out, const bf16* from) {
  asm volatile(
      "ldmatrix.sync.aligned.m8n8.x4.shared.b16 {%0, %1, %2, %3}, [%4];"
      : "=r"(out[0]), "=r"(out[1]), "=r"(out[2]), "=r"(out[3])
      : "l"(__cvta_generic_to_shared(from)));
}

// the same with rows and columns exchanged
__device__ void deal_columns(unsigned* out, const bf16* from) {
  asm volatile(
      "ldmatrix.sync.aligned.m8n8.x4.trans.shared.b16 {%0, %1, %2, %3}, [%4];"
      : "=r"(out[0]), "=r"(out[1]), "=r"(out[2]), "=r"(out[3])
      : "l"(__cvta_generic_to_shared(from)));
}

// two numbers, rounded to 16 bits, side by side in one register
__device__ unsigned pair(float low, float high) {
  __align__(4) bf16 two[2] = {__float2bfloat16(low), __float2bfloat16(high)};
  return *(unsigned*)two;
}

// the largest number, and the sum, of the four lanes that share two rows
__device__ float max_of_4(float v) {
  v = fmaxf(v, __shfl_xor_sync(0xffffffff, v, 2));
  return fmaxf(v, __shfl_xor_sync(0xffffffff, v, 1));
}

__device__ float sum_of_4(float v) {
  v += __shfl_xor_sync(0xffffffff, v, 2);
  return v + __shfl_xor_sync(0xffffffff, v, 1);
}

// Q, K, V, out: heads x places x 64, places a multiple of 64. Launch: dim3(places / 64, heads) thread blocks of 128 (a better order: section 8).
__global__ void flash(const bf16* Q, const bf16* K, const bf16* V, float* out, int places) {
  __shared__ __align__(16) bf16 q[64][64], k[64][64], v[64][64];
  int me = threadIdx.x, warp = me / 32, lane = me % 32, g = lane / 4, p = lane % 4 * 2;
  int head = blockIdx.y * places * 64;                  // where my head begins in memory
  int row = blockIdx.x * 64;                            // the first query of my thread block
  for (int j = 0; j < 4; j++) {                         // 64 queries, once
    int at = me * 8 + j * 1024;
    *(float4*)&q[at / 64][at % 64] = *(const float4*)&Q[head + row * 64 + at];
  }
  __syncthreads();
  unsigned a[4][4];                                     // my pairs of the 16 queries of my warp
  for (int part = 0; part < 4; part++) deal_rows(a[part], &q[warp * 16 + lane % 16][part * 16 + lane / 16 * 8]);

  float most[2] = {-INFINITY, -INFINITY};               // for my two queries: the largest score so far,
  float sum[2] = {0, 0};                                // the sum,
  float mix[8][4] = {};                                 // and my numbers of the results
  for (int tile = 0; tile <= row; tile += 64) {         // later tiles are left out
    float4 got_k[4], got_v[4];                          // 1. 64 keys and 64 values
    for (int j = 0; j < 4; j++) {
      int at = me * 8 + j * 1024;
      got_k[j] = *(const float4*)&K[head + tile * 64 + at];
      got_v[j] = *(const float4*)&V[head + tile * 64 + at];
    }
    for (int j = 0; j < 4; j++) {
      int at = me * 8 + j * 1024;
      *(float4*)&k[at / 64][at % 64] = got_k[j];
      *(float4*)&v[at / 64][at % 64] = got_v[j];
    }
    __syncthreads();

    float s[8][4] = {};                                 // 2. scores: 16 queries x 64 keys
    #pragma unroll
    for (int part = 0; part < 4; part++)
      #pragma unroll
      for (int n = 0; n < 4; n++) {
        unsigned x[4];
        deal_rows(x, &k[n * 16 + lane % 16][part * 16 + lane / 16 * 8]);
        unsigned left[2] = {x[0], x[2]}, right[2] = {x[1], x[3]};
        tensor_core(s[2 * n], a[part], left);
        tensor_core(s[2 * n + 1], a[part], right);
      }

    float now[2] = {most[0], most[1]};                  // 3. scale, hide, and the new largest score
    #pragma unroll
    for (int n = 0; n < 8; n++)
      for (int i = 0; i < 4; i++) {
        int query = row + warp * 16 + g + i / 2 * 8, key = tile + n * 8 + p + i % 2;
        s[n][i] = key > query ? -INFINITY : s[n][i] / 8;
        now[i / 2] = fmaxf(now[i / 2], s[n][i]);
      }
    now[0] = max_of_4(now[0]);
    now[1] = max_of_4(now[1]);

    for (int r = 0; r < 2; r++) {                       // 4. correct what is already added
      float factor = expf(most[r] - now[r]);
      sum[r] *= factor;
      for (int n = 0; n < 8; n++) {
        mix[n][2 * r] *= factor;
        mix[n][2 * r + 1] *= factor;
      }
      most[r] = now[r];
    }

    float add[2] = {0, 0};                              // 5. from scores to weights, and into the sum
    #pragma unroll
    for (int n = 0; n < 8; n++)
      for (int i = 0; i < 4; i++) {
        s[n][i] = expf(s[n][i] - most[i / 2]);
        add[i / 2] += s[n][i];
      }
    sum[0] += sum_of_4(add[0]);
    sum[1] += sum_of_4(add[1]);

    #pragma unroll
    for (int n = 0; n < 4; n++) {                       // 6. weights @ values, added to the results
      float *s0 = s[2 * n], *s1 = s[2 * n + 1];
      unsigned w[4] = {pair(s0[0], s0[1]), pair(s0[2], s0[3]), pair(s1[0], s1[1]), pair(s1[2], s1[3])};
      #pragma unroll
      for (int c = 0; c < 4; c++) {
        unsigned y[4];
        deal_columns(y, &v[n * 16 + lane % 16][c * 16 + lane / 16 * 8]);
        tensor_core(mix[2 * c], w, y);
        tensor_core(mix[2 * c + 1], w, y + 2);
      }
    }
    __syncthreads();
  }
  for (int n = 0; n < 8; n++)                           // divide once, at the end
    for (int i = 0; i < 4; i++)
      out[head + (row + warp * 16 + g + i / 2 * 8) * 64 + n * 8 + p + i % 2] = mix[n][i] / sum[i / 2];
}

const int heads = 32, places = 4096, n = heads * places * 64;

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
  bf16 *data[3], *cards[3];                             // Q, K, V: here, and on the card
  for (int t = 0; t < 3; t++) {
    data[t] = new bf16[n];
    for (int i = 0; i < n; i++) data[t][i] = __float2bfloat16(rand() % 4001 / 1000.0f - 2);   // -2 to 2
    CHECK(cudaMalloc(&cards[t], n * sizeof(bf16)));
    CHECK(cudaMemcpy(cards[t], data[t], n * sizeof(bf16), cudaMemcpyHostToDevice));
  }
  float *out = new float[n], *card_out;
  CHECK(cudaMalloc(&card_out, n * sizeof(float)));
  CHECK(cudaMemset(card_out, 255, n * sizeof(float)));  // old results must not look right
  cudaEvent_t before, after;
  CHECK(cudaEventCreate(&before));
  CHECK(cudaEventCreate(&after));
  float ms[41];
  for (int k = 0; k < 41; k++) {                        // 20 launches to warm up, 21 that count
    CHECK(cudaEventRecord(before));
    flash<<<dim3(places / 64, heads), 128>>>(cards[0], cards[1], cards[2], card_out, places);
    CHECK(cudaGetLastError());
    CHECK(cudaEventRecord(after));
    CHECK(cudaEventSynchronize(after));
    CHECK(cudaEventElapsedTime(&ms[k], before, after));
  }
  std::sort(ms + 20, ms + 41);
  CHECK(cudaMemcpy(out, card_out, n * sizeof(float), cudaMemcpyDeviceToHost));
  int wrong = 0;
  double largest = 0;
  for (int t = 0; t < 1000; t++) {                      // 1,000 results, spread over heads, queries and columns
    int h = t % heads, row = t * 331 % places, c = t * 7 % 64;
    double off = fabs(out[(h * places + row) * 64 + c] - right_result(data[0], data[1], data[2], h, row, c));
    if (!(off <= 0.02)) wrong++;
    largest = fmax(largest, off);
  }
  printf("flash: %.0f us, 1000 results checked, %d wrong, largest difference %.4f\n", ms[30] * 1000, wrong, largest);
}
