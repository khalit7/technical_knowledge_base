// Lesson 22, section 2: which calls does each recording mode refuse?
#include <cstdio>
#include <cuda_runtime.h>
__global__ void add_one(float* x) { x[threadIdx.x] += 1; }
int main() {
  float *x, *y; cudaMalloc(&x, 4 * 256); cudaStream_t s; cudaStreamCreate(&s); const char* name[] = {"Global", "ThreadLocal", "Relaxed"};
  for (int m = 0; m < 3; m++) for (int t = 0; t < 2; t++) {
    cudaGraph_t g = 0; cudaStreamBeginCapture(s, (cudaStreamCaptureMode)m); add_one<<<1, 256, 0, s>>>(x);
    cudaError_t e = t ? cudaStreamSynchronize(s) : cudaMalloc(&y, 1 << 20); cudaStreamEndCapture(s, &g); cudaGetLastError();
    printf("%s | %s | %s\n", name[m], t ? "cudaStreamSynchronize" : "cudaMalloc", cudaGetErrorString(e));
  }
}
