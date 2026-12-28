// A kernel that PyTorch calls (lesson 20 shows the proper way). WRONG on purpose: <= writes y[n].
#include <cuda_runtime.h>
__global__ void square(const float* x, float* y, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i <= n) y[i] = x[i] * x[i];
}
extern "C" void run_square(const float* x, float* y, int n) { square<<<n / 256 + 1, 256>>>(x, y, n); }
