// What a launch says to a tile of T x T with P results for each thread: threads = T x T / P, shared memory = 2 tiles x T x T x 4 bytes, asked for at the launch (dynamic shared memory).
#include <cstdio>
#include <cuda_runtime.h>
__global__ void two_tiles(float* y) { extern __shared__ float s[]; int t = threadIdx.x; s[t] = t; __syncthreads(); y[t] = s[blockDim.x - 1 - t]; }
int main() {
  float* y; cudaMalloc(&y, 1 << 20); int a, b, c; cudaDeviceGetAttribute(&a, cudaDevAttrMaxSharedMemoryPerBlock, 0); cudaDeviceGetAttribute(&b, cudaDevAttrMaxSharedMemoryPerBlockOptin, 0); cudaDeviceGetAttribute(&c, cudaDevAttrMaxSharedMemoryPerMultiprocessor, 0);
  printf("limits | %d | %d | %d\n", a, b, c);
  for (int optin = 0; optin < 2; optin++) for (int T : {8, 16, 32, 64, 72, 80, 96, 112, 128}) for (int P : {1, 4, 16, 64}) {
    int threads = T * T / P, bytes = 2 * T * T * 4; cudaError_t o = cudaSuccess;
    if (optin) { if (bytes <= a) continue; o = cudaFuncSetAttribute(two_tiles, cudaFuncAttributeMaxDynamicSharedMemorySize, bytes); }
    cudaGetLastError(); two_tiles<<<1, threads, bytes>>>(y); cudaError_t e = cudaGetLastError();
    printf("%s | %d | %d | %d | %d | %s | %s\n", optin ? "opt-in" : "plain", T, P, threads, bytes, optin ? cudaGetErrorString(o) : "-", cudaGetErrorString(e));
  }
}
