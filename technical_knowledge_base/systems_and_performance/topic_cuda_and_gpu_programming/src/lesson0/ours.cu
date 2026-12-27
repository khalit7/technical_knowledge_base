// The square kernel as a library, so that big.py can start it from Python.
#include <cuda_runtime.h>
__global__ void square(const float* x, float* y, int n) { int i = blockIdx.x * blockDim.x + threadIdx.x; if (i < n) y[i] = x[i] * x[i]; }
extern "C" int go(const float* x, float* y, int n, cudaStream_t s) { square<<<(n + 255) / 256, 256, 0, s>>>(x, y, n); return cudaGetLastError(); }
