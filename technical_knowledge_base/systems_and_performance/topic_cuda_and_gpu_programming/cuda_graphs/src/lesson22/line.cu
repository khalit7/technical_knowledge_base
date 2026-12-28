// Lesson 22, section 1: 2,000 launches of add_one in one stream, then 20 starts of a CUDA graph of 100, for the timeline (nsys): how long does a kernel work, how long is the pause to the next?
#include <cuda_runtime.h>
__global__ void add_one(float* x, int n) { int i = blockIdx.x * blockDim.x + threadIdx.x; if (i < n) x[i] += 1; }
int main() {
  const int n = 4096; float* x; cudaMalloc(&x, 4 * n); cudaMemset(x, 0, 4 * n); cudaStream_t s; cudaStreamCreate(&s); cudaGraph_t g; cudaGraphExec_t e;
  for (int k = 0; k < 2000; k++) add_one<<<n / 256, 256, 0, s>>>(x, n);
  cudaStreamSynchronize(s); cudaStreamBeginCapture(s, cudaStreamCaptureModeGlobal); for (int k = 0; k < 100; k++) add_one<<<n / 256, 256, 0, s>>>(x, n); cudaStreamEndCapture(s, &g); cudaGraphInstantiate(&e, g, 0);
  for (int k = 0; k < 20; k++) { cudaGraphLaunch(e, s); cudaStreamSynchronize(s); }
}
