// Which matrix brings which bytes into the L1 cache? The plain kernel, reading only A, only B, or both: all thread blocks of the GPT's wide layer, one thread block alone, one warp alone. One launch each, for the profiler.
#include <cstdio>
#include <cuda_runtime.h>
template <int WHICH> __global__ void reads(const float* A, const float* B, float* C, int rows, int inner, int cols) {
  int row = blockIdx.y * blockDim.y + threadIdx.y, col = blockIdx.x * blockDim.x + threadIdx.x; float sum = 0;
  for (int k = 0; k < inner; k++) { float a = WHICH & 1 ? A[row * inner + k] : 1.f, b = WHICH & 2 ? B[k * cols + col] : 1.f; sum += a * b; }
  C[row * cols + col] = sum;
}
int main() {
  const int R = 512, K = 256, N = 1024; float *a, *b, *c; cudaMalloc(&a, 4 * R * K); cudaMalloc(&b, 4 * K * N); cudaMalloc(&c, 4 * R * N); cudaMemset(a, 0, 4 * R * K); cudaMemset(b, 0, 4 * K * N);
  dim3 all(N / 16, R / 16), block(16, 16), warp(16, 2);
  reads<1><<<all, block>>>(a, b, c, R, K, N); reads<2><<<all, block>>>(a, b, c, R, K, N); reads<3><<<all, block>>>(a, b, c, R, K, N);
  reads<1><<<1, block>>>(a, b, c, R, K, N); reads<2><<<1, block>>>(a, b, c, R, K, N);
  reads<1><<<1, warp>>>(a, b, c, R, K, N); reads<2><<<1, warp>>>(a, b, c, R, K, N);
  printf("%s\n", cudaGetErrorString(cudaGetLastError())); return cudaDeviceSynchronize();
}
