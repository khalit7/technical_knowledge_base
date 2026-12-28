// a matrix of a billion weights times one vector: with weights of 32 bits, and with weights of 4 bits
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>

#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

// the sum over the 32 lanes of a warp; every lane gets it
__device__ float warp_sum(float v) {
  for (int d = 16; d > 0; d /= 2)
    v += __shfl_xor_sync(0xffffffff, v, d);
  return v;
}

__global__ void times32(const float* W, const float* x, float* y, int rows, int cols) {
  int lane = threadIdx.x % 32;
  int row = blockIdx.x * (blockDim.x / 32) + threadIdx.x / 32;
  if (row >= rows) return;
  float sum = 0;
  for (int c = lane; c < cols; c += 32)
    sum += W[row * cols + c] * x[c];
  sum = warp_sum(sum);
  if (lane == 0) y[row] = sum;
}

__global__ void times4(const unsigned* codes, const float* scale, const float* x, float* y, int rows, int cols) {
  int lane = threadIdx.x % 32;
  int row = blockIdx.x * (blockDim.x / 32) + threadIdx.x / 32;
  if (row >= rows) return;
  int words = cols / 8;                       // a word holds 8 weights
  float sum = 0;
  for (int i = lane; i < words; i += 32) {
    unsigned word = codes[row * words + i];
    float part = 0;
    for (int k = 0; k < 8; k++) {
      int code = (word >> (4 * k)) & 15;
      part += (code - 8) * x[i * 8 + k];
    }
    sum += part * scale[(row * words + i) / 4];   // 4 words share a scale
  }
  sum = warp_sum(sum);
  if (lane == 0) y[row] = sum;
}

// weight number k of a word, not yet times the scale
__device__ int weight(unsigned word, int k) {
  int code = (word >> (4 * k)) & 15;
  return code - 8;
}

// the same as times4, but x is read four numbers at a time
__global__ void times4_wide(const unsigned* codes, const float* scale, const float4* x, float* y, int rows, int cols) {
  int lane = threadIdx.x % 32;
  int row = blockIdx.x * (blockDim.x / 32) + threadIdx.x / 32;
  if (row >= rows) return;
  int words = cols / 8;
  float sum = 0;
  for (int i = lane; i < words; i += 32) {
    unsigned word = codes[row * words + i];
    float4 a = x[i * 2];                      // the numbers 0 to 3 of the eight
    float4 b = x[i * 2 + 1];                  // the numbers 4 to 7
    float part = weight(word, 0) * a.x + weight(word, 1) * a.y + weight(word, 2) * a.z + weight(word, 3) * a.w
               + weight(word, 4) * b.x + weight(word, 5) * b.y + weight(word, 6) * b.z + weight(word, 7) * b.w;
    sum += part * scale[(row * words + i) / 4];
  }
  sum = warp_sum(sum);
  if (lane == 0) y[row] = sum;
}

const int rows = 262144, cols = 4096, n = rows * cols;   // n = 1,073,741,824
float *cW, *cx, *cscale, *cy;
unsigned* ccodes;

void launch(int what) {
  if (what == 0) times32<<<(rows + 7) / 8, 256>>>(cW, cx, cy, rows, cols);
  if (what == 1) times4<<<(rows + 7) / 8, 256>>>(ccodes, cscale, cx, cy, rows, cols);
  if (what == 2) times4_wide<<<(rows + 7) / 8, 256>>>(ccodes, cscale, (float4*)cx, cy, rows, cols);
  CHECK(cudaGetLastError());
}

// for qsort: which of two times is smaller?
int smaller(const void* a, const void* b) {
  float p = *(float*)a, q = *(float*)b;
  return (p > q) - (p < q);
}

// microseconds on the card: 100 launches to warm up, then the middle of 21
float middle(int what) {
  cudaEvent_t before, after;
  CHECK(cudaEventCreate(&before));
  CHECK(cudaEventCreate(&after));
  float ms[121];
  for (int k = 0; k < 121; k++) {
    CHECK(cudaEventRecord(before));
    launch(what);
    CHECK(cudaEventRecord(after));
    CHECK(cudaEventSynchronize(after));
    CHECK(cudaEventElapsedTime(&ms[k], before, after));
  }
  qsort(ms + 100, 21, sizeof(float), smaller);
  return ms[110] * 1000;
}

// packs 32 weights: one scale, and 8 codes in each of 4 words
void pack(const float* w, unsigned* codes, float* scale) {
  float largest = 0;
  for (int i = 0; i < 32; i++) largest = fmaxf(largest, fabsf(w[i]));
  *scale = largest > 0 ? largest / 7 : 1;
  for (int i = 0; i < 4; i++) codes[i] = 0;
  for (int i = 0; i < 32; i++) {
    unsigned code = lroundf(w[i] / *scale) + 8;    // 1 to 15
    codes[i / 8] |= code << (4 * (i % 8));
  }
}

int main() {
  float* W = new float[n];
  unsigned* codes = new unsigned[n / 8];
  float* scale = new float[n / 32];
  float x[cols];
  float* y = new float[rows];
  unsigned chance = 1;
  for (int i = 0; i < n; i++) {               // numbers by chance, from -1 to 1
    chance = chance * 1664525 + 1013904223;
    W[i] = (chance >> 8) / 8388608.0f - 1;
  }
  for (int c = 0; c < cols; c++) x[c] = (c * 1365 % 4096 - 2048) / 256.0f;   // 4,096 different numbers from -8 to 8
  for (int g = 0; g < n / 32; g++) pack(W + g * 32, codes + g * 4, scale + g);
  printf("32 bits: %.0f MB, 4 bits: %.0f MB of codes and %.0f MB of scales\n", n * 4.0 / 1e6, n / 2.0 / 1e6, n / 32 * 4.0 / 1e6);

  CHECK(cudaMalloc(&cW, n * sizeof(float)));
  CHECK(cudaMalloc(&ccodes, n / 8 * sizeof(unsigned)));
  CHECK(cudaMalloc(&cscale, n / 32 * sizeof(float)));
  CHECK(cudaMalloc(&cx, cols * sizeof(float)));
  CHECK(cudaMalloc(&cy, rows * sizeof(float)));
  CHECK(cudaMemcpy(cW, W, n * sizeof(float), cudaMemcpyHostToDevice));
  CHECK(cudaMemcpy(ccodes, codes, n / 8 * sizeof(unsigned), cudaMemcpyHostToDevice));
  CHECK(cudaMemcpy(cscale, scale, n / 32 * sizeof(float), cudaMemcpyHostToDevice));
  CHECK(cudaMemcpy(cx, x, cols * sizeof(float), cudaMemcpyHostToDevice));

  const char* name[] = {"times32", "times4", "times4_wide"};
  for (int what = 0; what < 3; what++) {
    float us = middle(what);
    CHECK(cudaMemset(cy, 0xff, rows * sizeof(float)));   // fill with nan
    launch(what);
    CHECK(cudaMemcpy(y, cy, rows * sizeof(float), cudaMemcpyDeviceToHost));
    int wrong = 0;
    double usual = 0, moved = 0;
    for (int r = 0; r < rows; r++) {      // the slow and clear way, with 64 bits
      double own = 0, full = 0, size = 0;
      for (int c = 0; c < cols; c++) {
        int i = r * cols + c;
        double w = W[i];
        full += w * x[c];
        if (what > 0) {                   // unpack this weight
          int code = codes[i / 8] >> (4 * (i % 8)) & 15;
          w = (code - 8) * (double)scale[i / 32];
        }
        own += w * x[c];
        size += fabs(w * x[c]);
      }
      if (!(fabs(y[r] - own) <= 1e-6 * size)) wrong++;
      usual += fabs(full) / rows;             // the mean, without signs
      moved += fabs(y[r] - full) / rows;
    }
    printf("%-12s %5.0f us   wrong: %d   against the original weights: %.3g off, of %.0f\n", name[what], us, wrong, moved, usual);
  }
}
