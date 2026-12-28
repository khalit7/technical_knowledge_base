// softmax of rows of 64 scores, one warp for each row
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

// the same with the largest number
__device__ float warp_max(float v) {
  for (int d = 16; d > 0; d /= 2)
    v = fmaxf(v, __shfl_xor_sync(0xffffffff, v, d));
  return v;
}

// rows of 64 scores: lane 5 takes the numbers 5 and 37 of its row
__global__ void softmax(const float* x, float* y, int rows) {
  int lane = threadIdx.x % 32;
  int row = blockIdx.x * (blockDim.x / 32) + threadIdx.x / 32;
  if (row >= rows) return;
  long long i = (long long)row * 64 + lane;
  float a = x[i], b = x[i + 32];
  float m = warp_max(fmaxf(a, b));
  a = expf(a - m);
  b = expf(b - m);
  float s = warp_sum(a + b);
  y[i] = a / s;
  y[i + 32] = b / s;
}

int smaller(const void* a, const void* b) {
  return *(float*)a < *(float*)b ? -1 : 1;
}

int main() {
  const int rows = 2097152, cols = 64, n = rows * cols;
  float* x = new float[n];
  float* y = new float[n];
  for (int i = 0; i < n; i++) x[i] = i * 7 % 23 * 0.25f - 3;
  x[5 * cols + 3] = 100;

  float *cx, *cy;
  CHECK(cudaMalloc(&cx, n * sizeof(float)));
  CHECK(cudaMalloc(&cy, n * sizeof(float)));
  CHECK(cudaMemcpy(cx, x, n * sizeof(float), cudaMemcpyHostToDevice));

  cudaEvent_t before, after;
  CHECK(cudaEventCreate(&before));
  CHECK(cudaEventCreate(&after));
  float ms[121];
  for (int k = 0; k < 121; k++) {
    CHECK(cudaEventRecord(before));
    softmax<<<(rows + 7) / 8, 256>>>(cx, cy, rows);
    CHECK(cudaGetLastError());
    CHECK(cudaEventRecord(after));
    CHECK(cudaEventSynchronize(after));
    CHECK(cudaEventElapsedTime(&ms[k], before, after));
  }
  qsort(ms + 100, 21, sizeof(float), smaller);
  CHECK(cudaMemcpy(y, cy, n * sizeof(float), cudaMemcpyDeviceToHost));

  int bad = 0;
  for (int r = 0; r < rows; r++) {
    float sum = 0;
    for (int c = 0; c < cols; c++) sum += y[r * cols + c];
    if (!(fabsf(sum - 1) < 1e-5f)) bad++;
  }
  for (int r = 4; r < 6; r++) {
    printf("row %d:", r);
    for (int c = 0; c < 6; c++) printf(" %.4f", y[r * cols + c]);
    printf(" ...\n");
  }
  printf("rows that do not add up to 1: %d of %d\n", bad, rows);
  printf("%.0f us\n", ms[110] * 1000);
}
