// WRONG on purpose: softmax straight from its formula, one thread for each row
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>

#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

__global__ void softmax(const float* x, float* y, int rows, int cols) {
  int row = blockIdx.x * blockDim.x + threadIdx.x;
  if (row >= rows) return;
  long long first = (long long)row * cols;
  float s = 0;
  for (int c = 0; c < cols; c++) s += expf(x[first + c]);
  for (int c = 0; c < cols; c++) y[first + c] = expf(x[first + c]) / s;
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
    softmax<<<(rows + 255) / 256, 256>>>(cx, cy, rows, cols);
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
