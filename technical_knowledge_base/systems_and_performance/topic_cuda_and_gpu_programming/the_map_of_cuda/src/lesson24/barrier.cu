// WRONG on purpose, for comparison with halvings.cu: the threads of one warp wait at two different barriers
#include <cstdio>
#include <cuda_runtime.h>

__global__ void parted(int* y) {
  __shared__ int s[256];
  int t = threadIdx.x;
  if (t % 2 == 0) { s[t] = t; __syncthreads(); y[0] = s[(t + 2) % 256]; }
  else { s[t] = 2 * t; __syncthreads(); y[1] = s[(t + 4) % 256]; }
}

int main() {
  int* cy;
  cudaMalloc(&cy, 2 * sizeof(int));
  printf("launch\n");
  fflush(stdout);
  parted<<<1, 256>>>(cy);
  cudaDeviceSynchronize();
  printf("done\n");
}
