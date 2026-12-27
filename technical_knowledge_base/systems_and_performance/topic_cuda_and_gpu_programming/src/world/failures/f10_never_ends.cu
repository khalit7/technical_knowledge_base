// seconds: 8
// Lesson 5: a kernel that waits for something that never comes. The processor waits with it; the time limit of `card` ends the program (8 seconds here, 90 otherwise).
#include <cstdio>
#include <cuda_runtime.h>
__global__ void wait_for(volatile int* flag) { while (*flag == 0) { } }                          // nobody writes to flag
int main() {
  int* flag; cudaMalloc(&flag, 4); cudaMemset(flag, 0, 4); wait_for<<<1, 32>>>(flag);
  printf("launched: %s\n", cudaGetErrorString(cudaGetLastError())); fflush(stdout);
  cudaDeviceSynchronize(); printf("never printed\n");
}
