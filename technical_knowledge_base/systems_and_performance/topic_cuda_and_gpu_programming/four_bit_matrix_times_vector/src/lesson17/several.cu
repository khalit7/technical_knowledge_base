// lesson 17: the 4-bit matrix times V vectors at once; each warp calculates R rows, so that a number of x is read once for all of them
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>

#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

const int V = 16, R = 8;                          // vectors at once, rows for each warp

__device__ float warp_sum(float v) {
  for (int d = 16; d > 0; d /= 2)
    v += __shfl_xor_sync(0xffffffff, v, d);
  return v;
}

__host__ __device__ int weight(unsigned word, int k) {
  return (int)((word >> (4 * k)) & 15) - 8;
}

// "#pragma unroll": the compiler writes the turns of the next loop one after the other, so that the arrays stay in registers
__global__ void several(const unsigned* codes, const float* scale, const float4* x, float* y, int rows, int cols) {
  int lane = threadIdx.x % 32;
  int first = (blockIdx.x * (blockDim.x / 32) + threadIdx.x / 32) * R;   // the warp has the rows from first to first + R - 1
  if (first >= rows) return;
  int words = cols / 8;
  float sum[R][V] = {};
  for (int i = lane; i < words; i += 32) {
    float w[R][8];
    #pragma unroll
    for (int r = 0; r < R; r++) {                 // R words, one from each row: unpack them
      int place = (first + r) * words + i;
      unsigned word = codes[place];
      float s = scale[place / 4];
      #pragma unroll
      for (int k = 0; k < 8; k++) w[r][k] = weight(word, k) * s;
    }
    #pragma unroll
    for (int v = 0; v < V; v++) {
      float4 a = x[v * (cols / 4) + i * 2];       // the vectors lie one after another; eight numbers of vector v: read once,
      float4 b = x[v * (cols / 4) + i * 2 + 1];
      #pragma unroll
      for (int r = 0; r < R; r++)                 // used for R rows
        sum[r][v] += w[r][0] * a.x + w[r][1] * a.y + w[r][2] * a.z + w[r][3] * a.w
                   + w[r][4] * b.x + w[r][5] * b.y + w[r][6] * b.z + w[r][7] * b.w;
    }
  }
  #pragma unroll
  for (int r = 0; r < R; r++)
    #pragma unroll
    for (int v = 0; v < V; v++) {
      float total = warp_sum(sum[r][v]);
      if (lane == 0) y[(first + r) * V + v] = total;
    }
}

int smaller(const void* a, const void* b) {
  float p = *(float*)a, q = *(float*)b;
  return (p > q) - (p < q);
}

int main() {
  const int rows = 262144, cols = 4096, words = rows * (cols / 8), scales = words / 4;   // rows: a multiple of R
  unsigned* codes = new unsigned[words];
  float* scale = new float[scales];
  float* x = new float[V * cols];
  float* y = new float[rows * V];
  unsigned chance = 1;
  for (int i = 0; i < words; i++) {               // eight codes by chance in each word
    chance = chance * 1664525 + 1013904223;
    codes[i] = chance ^ (chance >> 15);
  }
  for (int i = 0; i < scales; i++) {              // scales from 0.01 to 0.02
    chance = chance * 1664525 + 1013904223;
    scale[i] = 0.01f + (chance >> 8) / 16777216.0f / 100;
  }
  for (int i = 0; i < V * cols; i++) {            // numbers of x from -8 to 8
    chance = chance * 1664525 + 1013904223;
    x[i] = (chance >> 8) / 1048576.0f - 8;
  }
  unsigned* ccodes;
  float *cscale, *cx, *cy;
  CHECK(cudaMalloc(&ccodes, words * sizeof(unsigned)));
  CHECK(cudaMalloc(&cscale, scales * sizeof(float)));
  CHECK(cudaMalloc(&cx, V * cols * sizeof(float)));
  CHECK(cudaMalloc(&cy, rows * V * sizeof(float)));
  CHECK(cudaMemcpy(ccodes, codes, words * sizeof(unsigned), cudaMemcpyHostToDevice));
  CHECK(cudaMemcpy(cscale, scale, scales * sizeof(float), cudaMemcpyHostToDevice));
  CHECK(cudaMemcpy(cx, x, V * cols * sizeof(float), cudaMemcpyHostToDevice));
  CHECK(cudaMemset(cy, 0xff, rows * V * sizeof(float)));   // fill with nan

  cudaEvent_t before, after;
  CHECK(cudaEventCreate(&before));
  CHECK(cudaEventCreate(&after));
  float ms[121];
  for (int k = 0; k < 121; k++) {                 // 100 launches to warm up, then the middle of 21
    CHECK(cudaEventRecord(before));
    several<<<rows / R / 8, 256>>>(ccodes, cscale, (float4*)cx, cy, rows, cols);
    CHECK(cudaGetLastError());
    CHECK(cudaEventRecord(after));
    CHECK(cudaEventSynchronize(after));
    CHECK(cudaEventElapsedTime(&ms[k], before, after));
  }
  qsort(ms + 100, 21, sizeof(float), smaller);
  CHECK(cudaMemcpy(y, cy, rows * V * sizeof(float), cudaMemcpyDeviceToHost));
  int wrong = 0, seen = 0;
  for (int r = 0; r < rows; r += 63)              // every 63rd row, the slow and clear way, with 64 bits
    for (int v = 0; v < V; v++) {
      double own = 0, size = 0;
      for (int c = 0; c < cols; c++) {
        int i = r * cols + c;
        double p = weight(codes[i / 8], i % 8) * (double)scale[i / 32] * x[v * cols + c];
        own += p;
        size += fabs(p);
      }
      seen++;
      if (!(fabs(y[r * V + v] - own) <= 1e-6 * size)) wrong++;
    }
  printf("%d vectors, %d rows for each warp: %.0f us, wrong: %d of %d\n", V, R, ms[110] * 1000, wrong, seen);
}
