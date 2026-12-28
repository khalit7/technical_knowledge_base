#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>

#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

__global__ void square(const float* x, float* y, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) y[i] = x[i] * x[i];
}

int main() {
  cudaDeviceProp card;                                // what one SM of this card has
  CHECK(cudaGetDeviceProperties(&card, 0));
  printf("SMs %d, threads per SM %d, registers per SM %d\n", card.multiProcessorCount, card.maxThreadsPerMultiProcessor, card.regsPerMultiprocessor);

  cudaFuncAttributes k;                               // what the kernel needs
  CHECK(cudaFuncGetAttributes(&k, square));
  printf("square: registers %d, shared memory %zu bytes, largest thread block %d\n", k.numRegs, k.sharedSizeBytes, k.maxThreadsPerBlock);

  int fit, size, least;
  CHECK(cudaOccupancyMaxActiveBlocksPerMultiprocessor(&fit, square, 256, 0));
  printf("thread blocks of 256 at once on an SM: %d\n", fit);
  CHECK(cudaOccupancyMaxPotentialBlockSize(&least, &size, square, 0, 0));
  printf("size that fills an SM: %d, and %d thread blocks fill the card\n", size, least);
}
