#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>

#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

const int n = 67108864;     // numbers; a multiple of 512, so no thread is without one
const int fields = 8;       // numbers in one row of the table

// A: take the first number of each row
__global__ void a_slow(const float* table, float* y) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  y[i] = table[i * fields];
}
// the same from an array that holds only these numbers
__global__ void a_cured(const float* first, float* y) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  y[i] = first[i];
}

// B: 224 steps for each number, the warps of a thread block take turns
__global__ void b_slow(const float* x, float* y) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  int warp = threadIdx.x / 32;
  float v = x[i];
  for (int turn = 0; turn < 16; turn++) {
    if (warp == turn)
      for (int k = 0; k < 224; k++) v = v * 0.99f + 0.01f;
    __syncthreads();
  }
  y[i] = v;
}
// the same without taking turns
__global__ void b_cured(const float* x, float* y) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  float v = x[i];
  for (int k = 0; k < 224; k++) v = v * 0.99f + 0.01f;
  y[i] = v;
}

// C: make each number smaller until it is not above 1
__global__ void c_slow(const float* x, float* y) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  float v = x[i];
  while (v > 1) v = v * 0.99f;
  y[i] = v;
}

// launch number `which`: 0 A, 1 A cured, 2 B, 3 B cured, 4 C, 5 C on sorted numbers
const char* name[6] = {"A", "A, own array", "B", "B, no barrier", "C", "C, sorted"};
void launch(int which, float** in, float* y) {
  if (which == 0) a_slow<<<n / 512, 512>>>(in[0], y);
  if (which == 1) a_cured<<<n / 512, 512>>>(in[1], y);
  if (which == 2) b_slow<<<n / 512, 512>>>(in[2], y);
  if (which == 3) b_cured<<<n / 512, 512>>>(in[3], y);
  if (which == 4) c_slow<<<n / 512, 512>>>(in[4], y);
  if (which == 5) c_slow<<<n / 512, 512>>>(in[5], y);
  CHECK(cudaGetLastError());
}

// what the processor gets for number i
float right(int which, float** host, int i) {
  if (which == 0) return host[0][(size_t)i * fields];
  float v = host[which][i];
  if (which == 2 || which == 3) for (int k = 0; k < 224; k++) v = fmaf(v, 0.99f, 0.01f);
  if (which >= 4) while (v > 1) v = v * 0.99f;
  return v;
}

int main(int words, char** word) {
  bool once = words > 1;                         // ./three once: one launch of each, for the profiler
  float *host[6], *card[6], *y, *back = new float[n];
  size_t length[6] = {(size_t)n * fields, n, n, n, n, n};
  for (int w = 0; w < 6; w++) host[w] = new float[length[w]];
  for (size_t i = 0; i < length[0]; i++) host[0][i] = i % 1000 * 0.25f;
  for (int i = 0; i < n; i++) {
    host[1][i] = host[0][(size_t)i * fields];
    host[2][i] = host[3][i] = i % 1000 * 0.002f - 1;
    host[4][i] = host[5][i] = i % 32 == 7 ? 33.5f : 1.08f;   // 350 steps, or 8
  }
  std::sort(host[5], host[5] + n);
  for (int w = 0; w < 6; w++) {
    CHECK(cudaMalloc(&card[w], length[w] * sizeof(float)));
    CHECK(cudaMemcpy(card[w], host[w], length[w] * sizeof(float), cudaMemcpyHostToDevice));
  }
  CHECK(cudaMalloc(&y, n * sizeof(float)));

  cudaEvent_t a, b;
  CHECK(cudaEventCreate(&a));
  CHECK(cudaEventCreate(&b));
  for (int w = 0; w < 6; w++) {
    if (once) { launch(w, card, y); CHECK(cudaDeviceSynchronize()); continue; }
    float t[121];                                // 100 launches to warm up, 21 that count
    for (int r = 0; r < 121; r++) {
      CHECK(cudaEventRecord(a));
      launch(w, card, y);
      CHECK(cudaEventRecord(b));
      CHECK(cudaEventSynchronize(b));
      CHECK(cudaEventElapsedTime(&t[r], a, b));
    }
    std::sort(t + 100, t + 121);
    CHECK(cudaMemcpy(back, y, n * sizeof(float), cudaMemcpyDeviceToHost));
    int wrong = 0;
    for (int i = 0; i < n; i += 5) wrong += back[i] != right(w, host, i);
    printf("%-14s %6.0f us   %d wrong\n", name[w], t[110] * 1000, wrong);
  }
}
