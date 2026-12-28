#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>

#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

int main() {
  const int n = 16777216;
  const size_t bytes = n * sizeof(float);
  float *h, *back, *c;
  CHECK(cudaMallocHost(&h, bytes));                // pinned memory
  CHECK(cudaMallocHost(&back, bytes));             // pinned memory for the way back
  CHECK(cudaMalloc(&c, bytes));
  for (int i = 0; i < n; i++) { h[i] = 5; back[i] = -1; }

  cudaStream_t copies;
  CHECK(cudaStreamCreate(&copies));
  cudaEvent_t arrived;
  CHECK(cudaEventCreate(&arrived));

  CHECK(cudaMemcpyAsync(c, h, bytes, cudaMemcpyHostToDevice, copies));
  CHECK(cudaEventRecord(arrived, copies));
  CHECK(cudaEventSynchronize(arrived));            // wait until the copy is done
  h[n - 1] = 0;                                    // only now may the last number change

  CHECK(cudaMemcpyAsync(back, c, bytes, cudaMemcpyDeviceToHost, copies));
  CHECK(cudaEventRecord(arrived, copies));
  CHECK(cudaEventSynchronize(arrived));            // wait before you read
  printf("the last number on the card: %g\n", back[n - 1]);
}
