// WRONG on purpose: all threads look at one place and write to it
// The largest of 1,048,576 scores, five times on the same input.
#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>

#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

__global__ void largest(const float* x, float* best) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (x[i] > best[0]) best[0] = x[i];
}

const int n = 1048576;
static float x[n];

int main(int count, char** words) {
  int blocks = count > 1 ? atoi(words[1]) : n / 256;            // ./largest 1: only the first thread block
  float *cx, *cbest, best, right = -1000;
  for (int i = 0; i < n; i++) x[i] = rand() % 1000000 * 0.00001f;
  for (int i = 0; i < blocks * 256; i++) if (x[i] > right) right = x[i];
  CHECK(cudaMalloc(&cx, n * sizeof(float)));
  CHECK(cudaMalloc(&cbest, sizeof(float)));
  CHECK(cudaMemcpy(cx, x, n * sizeof(float), cudaMemcpyHostToDevice));

  for (int launch = 0; launch < 5; launch++) {
    best = -1000;
    CHECK(cudaMemcpy(cbest, &best, sizeof(float), cudaMemcpyHostToDevice));
    largest<<<blocks, 256>>>(cx, cbest);
    CHECK(cudaGetLastError());
    CHECK(cudaMemcpy(&best, cbest, sizeof(float), cudaMemcpyDeviceToHost));
    printf("%.5f  ", best);
  }
  printf(" (a loop on the processor: %.5f)\n", right);
}
