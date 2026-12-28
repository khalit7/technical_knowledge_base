// a million shares: every number divided by the sum of all numbers
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>

#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

// WRONG: divides before all thread blocks have added their part
__global__ void joined_wrong(const float* x, float* sum, float* y) {
  __shared__ float s[256];
  int t = threadIdx.x;
  int i = blockIdx.x * blockDim.x + t;
  float v = x[i];
  s[t] = v;
  for (int half = 128; half > 0; half /= 2) {
    __syncthreads();
    if (t < half) s[t] += s[t + half];
  }
  if (t == 0) s[0] += atomicAdd(&sum[0], s[0]);
  __syncthreads();
  y[i] = v / s[0];
}

// right, first launch: the sum
__global__ void add_all(const float* x, float* sum) {
  __shared__ float s[256];
  int t = threadIdx.x;
  s[t] = x[blockIdx.x * blockDim.x + t];
  for (int half = 128; half > 0; half /= 2) {
    __syncthreads();
    if (t < half) s[t] += s[t + half];
  }
  if (t == 0) atomicAdd(&sum[0], s[0]);
}

// right, second launch: the division
__global__ void divide(const float* x, const float* sum, float* y) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  y[i] = x[i] / sum[0];
}

const int n = 1048576;
float x[n], y[n];
float *cx, *cy, *csum;

void compare(const char* name, float right) {
  CHECK(cudaMemcpy(y, cy, n * sizeof(float), cudaMemcpyDeviceToHost));
  int bad = 0;
  double total = 0;
  for (int i = 0; i < n; i++) {
    float want = x[i] / right;
    if (!(fabsf(y[i] - want) <= 1e-6f * want)) bad++;
    total += y[i];
  }
  printf("%-13s %7d of %d wrong, all shares add up to %.2f\n", name, bad, n, total);
}

int main() {
  float right = 0;
  for (int i = 0; i < n; i++) {
    x[i] = i % 13 + 1;
    right += x[i];   // whole numbers: exact
  }
  CHECK(cudaMalloc(&cx, n * sizeof(float)));
  CHECK(cudaMalloc(&cy, n * sizeof(float)));
  CHECK(cudaMalloc(&csum, sizeof(float)));
  CHECK(cudaMemcpy(cx, x, n * sizeof(float), cudaMemcpyHostToDevice));

  CHECK(cudaMemset(csum, 0, sizeof(float)));
  joined_wrong<<<n / 256, 256>>>(cx, csum, cy);
  CHECK(cudaGetLastError());
  compare("one launch:", right);

  CHECK(cudaMemset(csum, 0, sizeof(float)));
  add_all<<<n / 256, 256>>>(cx, csum);
  divide<<<n / 256, 256>>>(cx, csum, cy);
  CHECK(cudaGetLastError());
  compare("two launches:", right);
}
