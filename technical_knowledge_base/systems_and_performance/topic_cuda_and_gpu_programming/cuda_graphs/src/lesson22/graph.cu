#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>

#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

__global__ void add_one(float* x, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) x[i] += 1;
}

// fetches one number from the card
float look(const float* x) {
  float v;
  CHECK(cudaMemcpy(&v, x, sizeof(float), cudaMemcpyDeviceToHost));
  return v;
}

int main() {
  const int n = 4096, kernels = 100;
  float* x;
  CHECK(cudaMalloc(&x, n * sizeof(float)));
  CHECK(cudaMemset(x, 0, n * sizeof(float)));
  cudaStream_t s;
  CHECK(cudaStreamCreate(&s));

  // 1. record: the launches are written down, not done
  cudaGraph_t graph;
  CHECK(cudaStreamBeginCapture(s, cudaStreamCaptureModeGlobal));
  for (int k = 0; k < kernels; k++) {
    add_one<<<n / 256, 256, 0, s>>>(x, n);
    CHECK(cudaGetLastError());
  }
  CHECK(cudaStreamEndCapture(s, &graph));
  printf("after recording:    x[5] = %g\n", look(x + 5));

  // 2. make it ready: check the list and prepare every launch
  cudaGraphExec_t ready;
  CHECK(cudaGraphInstantiate(&ready, graph, 0));
  printf("after making ready: x[5] = %g\n", look(x + 5));

  // 3. start all launches with one call, as often as we like
  for (int start = 1; start <= 3; start++) {
    CHECK(cudaGraphLaunch(ready, s));
    CHECK(cudaStreamSynchronize(s));
    printf("after start %d:      x[5] = %g\n", start, look(x + 5));
  }

  CHECK(cudaGraphExecDestroy(ready));
  CHECK(cudaGraphDestroy(graph));
  CHECK(cudaFree(x));
}
