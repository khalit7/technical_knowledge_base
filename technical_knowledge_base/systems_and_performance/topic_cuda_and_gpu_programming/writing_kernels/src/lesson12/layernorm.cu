// LayerNorm of rows of 256 numbers, one warp for each row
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

// lane 5 takes the numbers 5, 37, 69, ... 229 of its row
__global__ void layernorm(const float* x, const float* scale,
                          const float* shift, float* y, int rows) {
  int lane = threadIdx.x % 32;
  int row = blockIdx.x * (blockDim.x / 32) + threadIdx.x / 32;
  if (row >= rows) return;
  long long i = (long long)row * 256 + lane;

  float v[8], sum = 0;
  for (int k = 0; k < 8; k++) {
    v[k] = x[i + 32 * k];  // the only read of the row
    sum += v[k];
  }
  float mean = warp_sum(sum) / 256;

  float squares = 0;
  for (int k = 0; k < 8; k++) {
    v[k] -= mean;
    squares += v[k] * v[k];
  }
  float root = sqrtf(warp_sum(squares) / 256 + 1e-5f);

  for (int k = 0; k < 8; k++) {
    int c = lane + 32 * k;
    y[i + 32 * k] = v[k] / root * scale[c] + shift[c];
  }
}

// WRONG when the mean is large: mean and spread in one go
__global__ void layernorm_one_go(const float* x, const float* scale,
                                 const float* shift, float* y, int rows) {
  int lane = threadIdx.x % 32;
  int row = blockIdx.x * (blockDim.x / 32) + threadIdx.x / 32;
  if (row >= rows) return;
  long long i = (long long)row * 256 + lane;

  float v[8], sum = 0, squares = 0;
  for (int k = 0; k < 8; k++) {
    v[k] = x[i + 32 * k];
    sum += v[k];
    squares += v[k] * v[k];
  }
  float mean = warp_sum(sum) / 256;
  float var = warp_sum(squares) / 256 - mean * mean;
  float root = sqrtf(fmaxf(var, 0) + 1e-5f);

  for (int k = 0; k < 8; k++) {
    int c = lane + 32 * k;
    y[i + 32 * k] = (v[k] - mean) / root * scale[c] + shift[c];
  }
}

int main() {
  const int rows = 512, cols = 256, n = rows * cols;
  float *x = new float[n], *y = new float[n], one[cols], zero[cols];
  for (int c = 0; c < cols; c++) { one[c] = 1; zero[c] = 0; }
  float *cx, *cy, *cone, *czero;
  CHECK(cudaMalloc(&cx, n * sizeof(float)));
  CHECK(cudaMalloc(&cy, n * sizeof(float)));
  CHECK(cudaMalloc(&cone, sizeof(one)));
  CHECK(cudaMalloc(&czero, sizeof(zero)));
  CHECK(cudaMemcpy(cone, one, sizeof(one), cudaMemcpyHostToDevice));
  CHECK(cudaMemcpy(czero, zero, sizeof(zero), cudaMemcpyHostToDevice));

  printf("mean of the rows     two passes      one go\n");
  for (float middle : {0.0f, 30.0f, 300.0f, 3000.0f}) {
    srand(1);
    for (int i = 0; i < n; i++)
      x[i] = middle + (rand() % 2001 - 1000) * 0.00173f;
    CHECK(cudaMemcpy(cx, x, n * sizeof(float), cudaMemcpyHostToDevice));
    printf("%16.0f", middle);
    for (int way = 0; way < 2; way++) {
      CHECK(cudaMemset(cy, 0xff, n * sizeof(float)));
      if (way == 0) layernorm<<<rows / 8, 256>>>(cx, cone, czero, cy, rows);
      else layernorm_one_go<<<rows / 8, 256>>>(cx, cone, czero, cy, rows);
      CHECK(cudaGetLastError());
      CHECK(cudaMemcpy(y, cy, n * sizeof(float), cudaMemcpyDeviceToHost));
      double worst = 0;
      for (int r = 0; r < rows; r++) {
        double mean = 0, var = 0;
        for (int c = 0; c < cols; c++) mean += x[r * cols + c] / 256.0;
        for (int c = 0; c < cols; c++) var += pow(x[r * cols + c] - mean, 2) / 256;
        for (int c = 0; c < cols; c++) {
          double want = (x[r * cols + c] - mean) / sqrt(var + 1e-5);
          double off = fabs(y[r * cols + c] - want);
          if (!(off <= worst)) worst = off;
        }
      }
      printf("  %12.7f", worst);
    }
    printf("\n");
  }
}
