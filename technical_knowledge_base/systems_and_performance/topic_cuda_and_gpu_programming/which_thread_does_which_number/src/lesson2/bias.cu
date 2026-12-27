#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>
#define CHECK(call) { \
    cudaError_t e = (call); \
    if (e != cudaSuccess) { printf("%s: %s\n", #call, cudaGetErrorString(e)); exit(1); } \
  }

// WRONG on purpose: section 6 finds the mistake
__global__ void add_bias(const float* x, const float* bias, float* y,
                         int rows, int cols) {
  int row = blockIdx.y * blockDim.y + threadIdx.y;
  int col = blockIdx.x * blockDim.x + threadIdx.x;
  int i = row * cols + col;
  if (i < rows * cols) y[i] = x[i] + bias[col];
}

void test(int rows, int cols) {                        // at most 4,096 numbers and 64 columns
  int n = rows * cols;
  float x[4096], y[4096], bias[64];
  for (int i = 0; i < n; i++) x[i] = i;
  for (int c = 0; c < cols; c++) bias[c] = 1000 * (c + 1);

  float *cx, *cy, *cb;
  CHECK(cudaMalloc(&cx, n * sizeof(float)));
  CHECK(cudaMalloc(&cy, n * sizeof(float)));
  CHECK(cudaMalloc(&cb, cols * sizeof(float)));
  CHECK(cudaMemcpy(cx, x, n * sizeof(float), cudaMemcpyHostToDevice));
  CHECK(cudaMemcpy(cb, bias, cols * sizeof(float), cudaMemcpyHostToDevice));

  dim3 blocks((cols + 15) / 16, (rows + 15) / 16);     // columns first
  dim3 threads(16, 16);
  add_bias<<<blocks, threads>>>(cx, cb, cy, rows, cols);
  CHECK(cudaGetLastError());
  CHECK(cudaMemcpy(y, cy, n * sizeof(float), cudaMemcpyDeviceToHost));

  int wrong = 0, first = 0, in_column[64] = {0};       // compare with a loop
  for (int i = 0; i < n; i++)
    if (y[i] != x[i] + bias[i % cols]) {
      if (wrong == 0) first = i;
      wrong++; in_column[i % cols]++;
    }
  printf("%d rows x %d columns: %d of %d wrong\n", rows, cols, wrong, n);
  if (wrong > 0) {
    printf("  wrong ones per column:");
    for (int c = 0; c < cols; c++) if (in_column[c] > 0) printf("  column %d: %d", c, in_column[c]);
    printf("\n  y[%d] is %g, should be %g\n", first, y[first], x[first] + bias[first % cols]);
  }
  CHECK(cudaFree(cx)); CHECK(cudaFree(cy)); CHECK(cudaFree(cb));
}

int main() {
  test(64, 64);
  test(64, 43);
}
