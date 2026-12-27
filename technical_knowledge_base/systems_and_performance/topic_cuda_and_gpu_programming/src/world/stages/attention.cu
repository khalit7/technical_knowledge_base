// Lesson 16: causal attention in 32 bit, plain (with the whole table of scores in device memory) and online (the running largest score, sum and result only).
// Q, K, V: heads x T x 64, one after the other in memory; T a multiple of 16. Built as a library and called from s16_attention.py, which compares with PyTorch.
#include <cuda_runtime.h>
#include "rows.h"
constexpr int W = 64, N = 16;                                     // numbers per head; the online kernel works on tiles of 16 queries x 16 keys

// ---- plain: three kernels
__global__ void scores(const float* Q, const float* K, float* table, int T) {
  const int head = blockIdx.z, q = blockIdx.y * N + threadIdx.y, k = blockIdx.x * N + threadIdx.x; float s = 0;
  Q += ((size_t)head * T + q) * W; K += ((size_t)head * T + k) * W;
  for (int i = 0; i < W; i++) s += Q[i] * K[i];
  table[((size_t)head * T + q) * T + k] = k > q ? -INFINITY : s / 8;            // 8 is the square root of 64
}
__global__ void softmax(float* table, int rows, int T) {                        // one warp per row, in place
  const int lane = threadIdx.x % 32, row = blockIdx.x * (blockDim.x / 32) + threadIdx.x / 32; if (row >= rows) return;
  table += (size_t)row * T; float m = -INFINITY, s = 0;
  for (int k = lane; k < T; k += 32) m = fmaxf(m, table[k]);
  m = warp_max(m);
  for (int k = lane; k < T; k += 32) s += expf(table[k] - m);
  s = 1 / warp_sum(s);
  for (int k = lane; k < T; k += 32) table[k] = expf(table[k] - m) * s;
}
__global__ void mix(const float* table, const float* V, float* out, int T) {
  const int head = blockIdx.z, q = blockIdx.y * N + threadIdx.y, c = blockIdx.x * N + threadIdx.x; float s = 0;
  table += ((size_t)head * T + q) * T; V += (size_t)head * T * W + c;
  for (int k = 0; k < T; k++) s += table[k] * V[k * W];
  out[((size_t)head * T + q) * W + c] = s;
}

// ---- online: a thread block takes 16 queries and walks along the keys, 16 at a time
__global__ void online(const float* Q, const float* K, const float* V, float* out, int T) {
  __shared__ float4 q[N][W / 4], k[N][W / 4], v[N][W / 4]; __shared__ float p[N][N];
  const int r = threadIdx.y, c = threadIdx.x, first = blockIdx.x * N;           // thread (r, c): query r of the tile, key c of the tile, and 4 of the 64 results of query r
  const float4 *Q4 = (const float4*)Q + ((size_t)blockIdx.y * T + first) * (W / 4), *K4 = (const float4*)K + (size_t)blockIdx.y * T * (W / 4), *V4 = (const float4*)V + (size_t)blockIdx.y * T * (W / 4);
  q[r][c] = Q4[r * (W / 4) + c];
  float m = -INFINITY, sum = 0; float4 o = {0, 0, 0, 0};                          // the largest score so far, the sum of exp(score - m), the mixture that is not yet divided
  for (int tile = 0; tile <= first; tile += N) {                                // later keys are not looked at: causal
    k[r][c] = K4[(tile + r) * (W / 4) + c]; v[r][c] = V4[(tile + r) * (W / 4) + c];
    __syncthreads();
    float s = 0;
    for (int i = 0; i < W / 4; i++) { const float4 a = q[r][i], b = k[c][i]; s += a.x * b.x + a.y * b.y + a.z * b.z + a.w * b.w; }
    s = tile + c > first + r ? -INFINITY : s / 8;
    p[r][c] = s;
    __syncthreads();
    float old = m;
    for (int i = 0; i < N; i++) m = fmaxf(m, p[r][i]);                          // 1. a new largest score?
    __syncthreads();
    p[r][c] = expf(s - m);
    const float shrink = tile ? expf(old - m) : 0;                              // 2. what was added up so far was measured against the old one
    __syncthreads();
    sum *= shrink; o.x *= shrink; o.y *= shrink; o.z *= shrink; o.w *= shrink;
    for (int i = 0; i < N; i++) { const float e = p[r][i]; const float4 a = v[i][c]; sum += e; o.x += e * a.x; o.y += e * a.y; o.z += e * a.z; o.w += e * a.w; }   // 3. add the new tile
    __syncthreads();
  }
  ((float4*)out)[((size_t)blockIdx.y * T + first + r) * (W / 4) + c] = {o.x / sum, o.y / sum, o.z / sum, o.w / sum};                                               // 4. divide once
}

// ---- what Python calls: addresses and a stream; 0 means no error
extern "C" int attention_plain(const float* Q, const float* K, const float* V, float* table, float* out, int heads, int T, cudaStream_t s) {
  scores<<<dim3(T / N, T / N, heads), dim3(N, N), 0, s>>>(Q, K, table, T);
  softmax<<<(heads * T + 7) / 8, 256, 0, s>>>(table, heads * T, T);
  mix<<<dim3(W / N, T / N, heads), dim3(N, N), 0, s>>>(table, V, out, T);
  return cudaGetLastError();
}
extern "C" int attention_online(const float* Q, const float* K, const float* V, float* out, int heads, int T, cudaStream_t s) {
  online<<<dim3(T / N, heads), dim3(N, N), 0, s>>>(Q, K, V, out, T);
  return cudaGetLastError();
}
