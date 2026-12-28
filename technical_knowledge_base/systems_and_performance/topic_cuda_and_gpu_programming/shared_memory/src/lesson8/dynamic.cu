#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>

#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

// two tiles of 80 x 80 floats: 51,200 bytes, too many for __shared__ float a[80][80], b[80][80]
__global__ void two_tiles(float* y) {
  extern __shared__ float s[];          // no size here: the launch says how many bytes
  float* a = s;                         // the first tile begins at the start
  float* b = s + 80 * 80;               // the second one behind it
  int t = threadIdx.x;
  a[t] = t;
  b[t] = 2 * t;
  __syncthreads();
  y[t] = a[(t + 1) % blockDim.x] + b[(t + 1) % blockDim.x];
}

int main() {
  float *cy, y[256];
  int most, bytes = 2 * 80 * 80 * sizeof(float);
  CHECK(cudaMalloc(&cy, sizeof(y)));
  CHECK(cudaDeviceGetAttribute(&most, cudaDevAttrMaxSharedMemoryPerBlockOptin, 0));
  printf("we need %d bytes, this card allows %d\n", bytes, most);

  two_tiles<<<1, 256, bytes>>>(cy);     // the third number: bytes of shared memory for each thread block
  printf("without permission: %s\n", cudaGetErrorString(cudaGetLastError()));

  CHECK(cudaFuncSetAttribute(two_tiles, cudaFuncAttributeMaxDynamicSharedMemorySize, bytes));
  two_tiles<<<1, 256, bytes>>>(cy);
  printf("with permission: %s\n", cudaGetErrorString(cudaGetLastError()));
  CHECK(cudaMemcpy(y, cy, sizeof(y), cudaMemcpyDeviceToHost));
  printf("y[5] = %g, right: %d\n", y[5], 6 + 2 * 6);
  CHECK(cudaFree(cy));
}
