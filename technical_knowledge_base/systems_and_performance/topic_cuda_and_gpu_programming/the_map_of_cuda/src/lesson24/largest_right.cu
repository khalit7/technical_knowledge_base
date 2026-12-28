// The largest of 1,048,576 scores: each thread block has a place of its own, and the processor looks through these places.
#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>

#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

__global__ void largest(const float* x, float* best) {
  __shared__ float s[256];
  int t = threadIdx.x;
  s[t] = x[blockIdx.x * 256 + t];
  __syncthreads();                                              // all 256 scores are there
  if (t == 0) {
    float m = s[0];
    for (int k = 1; k < 256; k++) if (s[k] > m) m = s[k];
    best[blockIdx.x] = m;                                       // nobody else writes here
  }
}

const int n = 1048576, blocks = n / 256;
static float x[n], y[blocks];

int main() {
  float *cx, *cbest, right = -1000;
  for (int i = 0; i < n; i++) x[i] = rand() % 1000000 * 0.00001f;
  for (int i = 0; i < n; i++) if (x[i] > right) right = x[i];
  CHECK(cudaMalloc(&cx, n * sizeof(float)));
  CHECK(cudaMalloc(&cbest, blocks * sizeof(float)));
  CHECK(cudaMemcpy(cx, x, n * sizeof(float), cudaMemcpyHostToDevice));

  for (int launch = 0; launch < 5; launch++) {
    CHECK(cudaMemset(cbest, 0xff, blocks * sizeof(float)));     // NaN everywhere (lesson 5)
    largest<<<blocks, 256>>>(cx, cbest);
    CHECK(cudaGetLastError());
    CHECK(cudaMemcpy(y, cbest, blocks * sizeof(float), cudaMemcpyDeviceToHost));
    float best = y[0];
    for (int b = 1; b < blocks; b++) if (!(y[b] <= best)) best = y[b];   // written so that a NaN would show
    printf("%.5f  ", best);
  }
  printf(" (a loop on the processor: %.5f)\n", right);
}
