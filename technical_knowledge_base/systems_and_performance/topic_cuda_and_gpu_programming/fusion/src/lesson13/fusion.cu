// scale, mask and softmax of attention scores: as three kernels, and as one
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

__global__ void scale(const float* x, float* y, int n, float f) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) y[i] = x[i] * f;
}

__global__ void mask(const float* x, float* y, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i >= n) return;
  int col = i % 64;
  int row = i / 64;
  int last = row % 64;   // the last character that this row may see
  y[i] = col > last ? -INFINITY : x[i];
}

__global__ void softmax(const float* x, float* y, int rows) {
  int lane = threadIdx.x % 32;
  int row = blockIdx.x * (blockDim.x / 32) + threadIdx.x / 32;
  if (row >= rows) return;
  int i = row * 64 + lane;
  float v0 = x[i];
  float v1 = x[i + 32];
  float m = warp_max(fmaxf(v0, v1));
  v0 = expf(v0 - m);
  v1 = expf(v1 - m);
  float s = warp_sum(v0 + v1);
  y[i] = v0 / s;
  y[i + 32] = v1 / s;
}

__global__ void joined(const float* x, float* y, int rows, float f) {
  int lane = threadIdx.x % 32;
  int row = blockIdx.x * (blockDim.x / 32) + threadIdx.x / 32;
  if (row >= rows) return;
  int i = row * 64 + lane;
  int last = row % 64;   // new
  // the next two were: v0 = x[i] and v1 = x[i + 32]
  float v0 = lane > last ? -INFINITY : x[i] * f;
  float v1 = lane + 32 > last ? -INFINITY : x[i + 32] * f;
  float m = warp_max(fmaxf(v0, v1));
  v0 = expf(v0 - m);
  v1 = expf(v1 - m);
  float s = warp_sum(v0 + v1);
  y[i] = v0 / s;
  y[i + 32] = v1 / s;
}

const int rows = 2097152, n = rows * 64;
const float f = 0.125f;   // 1 / 8
float *cx, *ca, *cb, *cy;

void launch(int what) {
  if (what == 0 || what == 3) scale<<<(n + 255) / 256, 256>>>(cx, ca, n, f);
  if (what == 1 || what == 3) mask<<<(n + 255) / 256, 256>>>(ca, cb, n);
  if (what == 2 || what == 3) softmax<<<(rows + 7) / 8, 256>>>(cb, cy, rows);
  if (what == 4) joined<<<(rows + 7) / 8, 256>>>(cx, cy, rows, f);
  CHECK(cudaGetLastError());
}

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

int main() {
  float* x = new float[n];
  float* three = new float[n];
  float* one = new float[n];
  for (int i = 0; i < n; i++) x[i] = i * 7 % 23 - 11;
  CHECK(cudaMalloc(&cx, n * sizeof(float)));
  CHECK(cudaMalloc(&ca, n * sizeof(float)));
  CHECK(cudaMalloc(&cb, n * sizeof(float)));
  CHECK(cudaMalloc(&cy, n * sizeof(float)));
  CHECK(cudaMemcpy(cx, x, n * sizeof(float), cudaMemcpyHostToDevice));

  const char* name[] = {"scale", "mask", "softmax", "all three", "joined"};
  for (int what = 0; what < 5; what++) printf("%-9s %5.0f us\n", name[what], middle(what));

  CHECK(cudaMemset(cy, 0xff, n * sizeof(float)));   // fill with nan
  launch(3);
  CHECK(cudaMemcpy(three, cy, n * sizeof(float), cudaMemcpyDeviceToHost));
  CHECK(cudaMemset(cy, 0xff, n * sizeof(float)));
  launch(4);
  CHECK(cudaMemcpy(one, cy, n * sizeof(float), cudaMemcpyDeviceToHost));

  int bad3 = 0, bad1 = 0, differ = 0;
  float most = 0;
  for (int r = 0; r < rows; r++) {   // the slow and clear way, with 64 bits
    double e[64], sum = 0;
    for (int c = 0; c <= r % 64; c++) sum += e[c] = exp(x[r * 64 + c] / 8.0);
    for (int c = 0; c < 64; c++) {
      double right = c > r % 64 ? 0 : e[c] / sum;
      float t = three[r * 64 + c], o = one[r * 64 + c];
      if (!(fabs(t - right) <= 1e-6 * right)) bad3++;
      if (!(fabs(o - right) <= 1e-6 * right)) bad1++;
      if (t != o) differ++;
      if (fabsf(t - o) > most) most = fabsf(t - o);
    }
  }
  printf("wrong: %d with three kernels, %d with one\n", bad3, bad1);
  printf("not exactly alike: %d of %d, by at most %.1e\n", differ, n, most);
}
