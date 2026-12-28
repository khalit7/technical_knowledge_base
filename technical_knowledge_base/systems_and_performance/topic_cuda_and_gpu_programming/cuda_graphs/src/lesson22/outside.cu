#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>

#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

__global__ void add(float* x, float a, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) x[i] += a;
}

float look(const float* x) {
  float v;
  CHECK(cudaMemcpy(&v, x, sizeof(float), cudaMemcpyDeviceToHost));
  return v;
}

int main() {
  const int n = 4096;
  float* x;
  CHECK(cudaMalloc(&x, n * sizeof(float)));
  CHECK(cudaMemset(x, 0, n * sizeof(float)));
  cudaStream_t s;
  CHECK(cudaStreamCreateWithFlags(&s, cudaStreamNonBlocking));

  cudaGraph_t graph;
  CHECK(cudaStreamBeginCapture(s, cudaStreamCaptureModeGlobal));
  add<<<n / 256, 256, 0, s>>>(x, 1, n);
  CHECK(cudaGetLastError());
  add<<<n / 256, 256>>>(x, 10, n);
  CHECK(cudaGetLastError());
  add<<<n / 256, 256, 0, s>>>(x, 100, n);
  CHECK(cudaGetLastError());
  CHECK(cudaStreamEndCapture(s, &graph));
  printf("after recording: x[5] = %g\n", look(x + 5));

  cudaGraphExec_t ready;
  CHECK(cudaGraphInstantiate(&ready, graph, 0));
  for (int start = 1; start <= 3; start++) {
    CHECK(cudaGraphLaunch(ready, s));
    CHECK(cudaStreamSynchronize(s));
    printf("after start %d:   x[5] = %g\n", start, look(x + 5));
  }
}
