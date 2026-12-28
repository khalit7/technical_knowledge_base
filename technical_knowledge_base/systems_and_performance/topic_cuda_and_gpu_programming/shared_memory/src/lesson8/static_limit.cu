#include <cuda_runtime.h>
// WRONG on purpose: two tiles of 80 x 80 floats are 51,200 bytes
__global__ void too_much(float* y) {
  __shared__ float a[80][80], b[80][80];
  int t = threadIdx.x;
  a[0][t % 80] = y[t];
  b[0][t % 80] = y[t];
  __syncthreads();
  y[t] = a[0][79 - t % 80] + b[0][79 - t % 80];
}
int main() { }
