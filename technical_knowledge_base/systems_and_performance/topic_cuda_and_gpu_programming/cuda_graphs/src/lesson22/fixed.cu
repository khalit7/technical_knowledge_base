// Lesson 22, section 4: what a later start sees, and what it does not. y = a * x + 0, recorded once.
#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>
#define CHECK(call) if (cudaError_t e = (call)) { printf("%s: %s\n", #call, cudaGetErrorString(e)); exit(1); }
__global__ void times(const float* x, float* y, float a, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) y[i] = a * x[i];
}
int main() {
  int n = 4096;
  float a = 3, *x, *other, *y, v;
  CHECK(cudaMalloc(&x, n * sizeof(float)));
  CHECK(cudaMalloc(&other, n * sizeof(float)));
  CHECK(cudaMalloc(&y, n * sizeof(float)));
  float* h = new float[n];
  for (int i = 0; i < n; i++) h[i] = 2;
  CHECK(cudaMemcpy(x, h, n * sizeof(float), cudaMemcpyHostToDevice));
  for (int i = 0; i < n; i++) h[i] = 7;
  CHECK(cudaMemcpy(other, h, n * sizeof(float), cudaMemcpyHostToDevice));
  cudaStream_t s;
  CHECK(cudaStreamCreate(&s));
  cudaGraph_t graph;
  cudaGraphExec_t ready;
  CHECK(cudaStreamBeginCapture(s, cudaStreamCaptureModeGlobal));
  times<<<n / 256, 256, 0, s>>>(x, y, a, n);
  CHECK(cudaGetLastError());
  CHECK(cudaStreamEndCapture(s, &graph));
  CHECK(cudaGraphInstantiate(&ready, graph, 0));
#define START(what) CHECK(cudaGraphLaunch(ready, s)); CHECK(cudaStreamSynchronize(s)); CHECK(cudaMemcpy(&v, y + 5, sizeof(float), cudaMemcpyDeviceToHost)); printf("%s | y[5] = %g\n", what, v);
  START("as recorded: x holds 2, a = 3")
  a = 10;
  START("a = 10")
  float* old = x;
  x = other;
  START("x = other, an array of 7")
  CHECK(cudaMemcpy(old, h, n * sizeof(float), cudaMemcpyHostToDevice));
  START("7 copied into the recorded array")
  // changing values without making a new graph: record again with the new ones, hand them to the old graph
  cudaGraph_t again;
  CHECK(cudaStreamBeginCapture(s, cudaStreamCaptureModeGlobal));
  times<<<n / 256, 256, 0, s>>>(old, y, a, n);
  CHECK(cudaStreamEndCapture(s, &again));
  cudaGraphExecUpdateResultInfo info;
  CHECK(cudaGraphExecUpdate(ready, again, &info));
  START("after cudaGraphExecUpdate with a = 10")
}
