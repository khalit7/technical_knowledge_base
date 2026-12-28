#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>

#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

// one thread adds one column
__global__ void sum_columns(const float* x, float* out, int rows, int cols) {
  int col = blockIdx.x * blockDim.x + threadIdx.x;
  if (col < cols) {
    float s = 0;
    for (int row = 0; row < rows; row++) s += x[row * cols + col];
    out[col] = s;
  }
}

// one thread adds one row
__global__ void sum_rows(const float* x, float* out, int rows, int cols) {
  int row = blockIdx.x * blockDim.x + threadIdx.x;
  if (row < rows) {
    float s = 0;
    for (int col = 0; col < cols; col++) s += x[row * cols + col];
    out[row] = s;
  }
}

// one thread block of 256 threads adds one row together
__global__ void sum_rows_together(const float* x, float* out, int rows, int cols) {
  __shared__ float s[256];
  int row = blockIdx.x, t = threadIdx.x;
  float mine = 0;
  for (int col = t; col < cols; col += 256) mine += x[row * cols + col];
  s[t] = mine;
  for (int half = 128; half > 0; half /= 2) {
    __syncthreads();
    if (t < half) s[t] += s[t + half];
  }
  if (t == 0) out[row] = s[0];
}

// the middle of 21 times, in microseconds: the card's own clock, read by two events (lesson 6)
float middle(float* t) { std::sort(t, t + 21); return t[10] * 1000; }

int main() {
  const int rows = 16384, cols = 16000, n = rows * cols;     // 262,144,000 weights, 1.05 GB
  float *x = (float*)malloc(n * sizeof(float)), *out = (float*)malloc(rows * sizeof(float));
  float *cx, *cout;
  CHECK(cudaMalloc(&cx, n * sizeof(float)));
  CHECK(cudaMalloc(&cout, rows * sizeof(float)));
  for (int i = 0; i < n; i++) x[i] = i % 7 - 3;              // whole numbers, so that each sum is exact
  CHECK(cudaMemcpy(cx, x, n * sizeof(float), cudaMemcpyHostToDevice));

  // the right answers, by a loop on the processor
  float *by_col = (float*)calloc(cols, sizeof(float)), *by_row = (float*)calloc(rows, sizeof(float));
  for (int row = 0; row < rows; row++)
    for (int col = 0; col < cols; col++) { by_col[col] += x[row * cols + col]; by_row[row] += x[row * cols + col]; }

  cudaEvent_t start, stop;
  CHECK(cudaEventCreate(&start));
  CHECK(cudaEventCreate(&stop));
  const char* name[3] = {"columns, one thread each", "rows, one thread each", "rows, one thread block each"};
  for (int way = 0; way < 3; way++) {
    float t[221];                                            // 200 launches to warm up, then 21 that count
    for (int k = 0; k < 221; k++) {
      CHECK(cudaEventRecord(start));
      if (way == 0) sum_columns<<<(cols + 255) / 256, 256>>>(cx, cout, rows, cols);
      if (way == 1) sum_rows<<<(rows + 255) / 256, 256>>>(cx, cout, rows, cols);
      if (way == 2) sum_rows_together<<<rows, 256>>>(cx, cout, rows, cols);
      CHECK(cudaGetLastError());
      CHECK(cudaEventRecord(stop));
      CHECK(cudaEventSynchronize(stop));
      CHECK(cudaEventElapsedTime(&t[k], start, stop));
    }
    int m = way == 0 ? cols : rows, wrong = 0;
    CHECK(cudaMemcpy(out, cout, m * sizeof(float), cudaMemcpyDeviceToHost));
    for (int i = 0; i < m; i++) if (out[i] != (way == 0 ? by_col[i] : by_row[i])) wrong++;
    printf("%-28s %5.0f us, wrong: %d\n", name[way], middle(t + 200), wrong);
  }
  CHECK(cudaFree(cx));
  CHECK(cudaFree(cout));
}
