// Section 4, 5 and the live box: how many threads start, how many have a number, where the others would write.
// Every thread adds 1 to its own place in a list with much room behind the n numbers.
#include <cstdio>
#include <vector>
#include <cuda_runtime.h>

__global__ void with_if(int* seen, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) seen[i] += 1;
}
__global__ void without_if(int* seen, int n) {      // WRONG on purpose: threads past n write too
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  seen[i] += 1;
}

int main() {
  int N[] = {10, 100, 257, 1000, 1024, 4096, 65536, 100000, 1000000}, P[] = {4, 32, 64, 128, 256, 512, 1024};
  const int room = 1100000;
  int* seen; cudaMalloc(&seen, room * sizeof(int)); std::vector<int> back(room);
  printf("numbers per_block blocks started first_n_touched_once past_n_with_if past_n_without_if last_past error untouched_if_rounded_down\n");
  for (int n : N) for (int per : P) {
    int blocks = (n + per - 1) / per, once = 0, past[2] = {0, 0}, last = -1, left = 0; cudaError_t e = cudaSuccess;
    for (int k = 0; k < 2; k++) {
      cudaMemset(seen, 0, room * sizeof(int));
      if (k == 0) with_if<<<blocks, per>>>(seen, n); else without_if<<<blocks, per>>>(seen, n);
      if (cudaGetLastError()) e = cudaErrorUnknown;
      if (cudaMemcpy(back.data(), seen, room * sizeof(int), cudaMemcpyDeviceToHost)) e = cudaErrorUnknown;
      if (k == 0) for (int i = 0; i < n; i++) once += back[i] == 1;
      for (int i = n; i < room; i++) if (back[i]) { past[k]++; last = i; }
    }
    cudaMemset(seen, 0, room * sizeof(int));
    if (n / per) with_if<<<n / per, per>>>(seen, n);
    if (cudaGetLastError()) e = cudaErrorUnknown;
    cudaMemcpy(back.data(), seen, room * sizeof(int), cudaMemcpyDeviceToHost);
    for (int i = 0; i < n; i++) left += back[i] == 0;
    printf("%d %d %d %d %d %d %d %d %d %d\n", n, per, blocks, blocks * per, once, past[0], past[1], last, (int)e, left);
  }
}
