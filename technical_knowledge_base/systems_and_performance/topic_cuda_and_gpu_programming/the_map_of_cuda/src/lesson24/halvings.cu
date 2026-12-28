// WRONG on purpose: one kind of number never gets below 1
// How often must each number be halved until it is not above 1?
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <cuda_runtime.h>

#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

__global__ void halvings(const float* x, int* times) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  float v = x[i];
  int k = 0;
  while (v > 1) { v = v * 0.5f; k++; }
  times[i] = k;
}

const int n = 1048576;
static float x[n];
static int times[n];

int main(int count, char** words) {
  float score = count > 1 ? atof(words[1]) : 5;                 // the highest score of the day
  for (int i = 0; i < n; i++) x[i] = expf(i % 5);
  x[700001] = expf(score);
  float *cx; int *ctimes;
  CHECK(cudaMalloc(&cx, n * sizeof(float)));
  CHECK(cudaMalloc(&ctimes, n * sizeof(int)));
  CHECK(cudaMemcpy(cx, x, n * sizeof(float), cudaMemcpyHostToDevice));
  printf("launch\n");
  fflush(stdout);
  halvings<<<n / 256, 256>>>(cx, ctimes);
  CHECK(cudaGetLastError());
  CHECK(cudaMemcpy(times, ctimes, n * sizeof(int), cudaMemcpyDeviceToHost));
  printf("number 700,001 was halved %d times\n", times[700001]);
}
