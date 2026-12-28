// one line of Thrust in place of a kernel
#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>
#include <thrust/execution_policy.h>
#include <thrust/reduce.h>

#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

int main() {
  const int n = 1048576;
  float *loss = new float[n], *closs;
  for (int i = 0; i < n; i++) loss[i] = i * 7 % 23 * 0.25f;
  CHECK(cudaMalloc(&closs, n * sizeof(float)));
  CHECK(cudaMemcpy(closs, loss, n * sizeof(float), cudaMemcpyHostToDevice));

  float sum = thrust::reduce(thrust::device, closs, closs + n, 0.0f);
  printf("sum %.2f\n", sum);

  sum = thrust::reduce(thrust::device, closs, closs + n, 0);      // 0, not 0.0f
  printf("sum %.2f\n", sum);
}
