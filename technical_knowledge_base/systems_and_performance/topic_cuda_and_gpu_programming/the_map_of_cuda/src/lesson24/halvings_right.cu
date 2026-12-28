// How often must each number be halved until it is not above 1? With a limit for the loop, and a look at the input first.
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
  while (v > 1 && k < 200) { v = v * 0.5f; k++; }
  times[i] = k < 200 ? k : -1;                                  // -1: not finished, somebody has to look
}

const int n = 1048576;
static float x[n];
static int times[n];

int main(int count, char** words) {
  float score = count > 1 ? atof(words[1]) : 5;                 // the highest score of the day
  for (int i = 0; i < n; i++) x[i] = expf(i % 5);
  x[700001] = expf(score);
  int strange = 0, first = -1;
  for (int i = n - 1; i >= 0; i--)
    if (!std::isfinite(x[i])) { strange++; first = i; }
  printf("numbers that are inf or nan: %d, "
         "the first at place %d\n", strange, first);
  float *cx; int *ctimes;
  CHECK(cudaMalloc(&cx, n * sizeof(float)));
  CHECK(cudaMalloc(&ctimes, n * sizeof(int)));
  CHECK(cudaMemcpy(cx, x, n * sizeof(float), cudaMemcpyHostToDevice));
  halvings<<<n / 256, 256>>>(cx, ctimes);
  CHECK(cudaGetLastError());
  CHECK(cudaMemcpy(times, ctimes, n * sizeof(int), cudaMemcpyDeviceToHost));
  printf("number 700,001 was halved %d times\n", times[700001]);
}
