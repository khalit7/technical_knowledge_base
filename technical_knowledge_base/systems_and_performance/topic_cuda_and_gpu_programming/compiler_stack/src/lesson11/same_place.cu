#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>

#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

__global__ void plain(const float* a, float* b) {
  int i = threadIdx.x;
  b[i] = 2 * a[i];
  b[i] = b[i] + a[i];
}

__global__ void promise(const float* __restrict__ a, float* __restrict__ b) {
  int i = threadIdx.x;
  b[i] = 2 * a[i];
  b[i] = b[i] + a[i];
}

int main() {
  float one = 1, r[2];
  float *p, *q;
  CHECK(cudaMalloc(&p, sizeof(float)));
  CHECK(cudaMalloc(&q, sizeof(float)));

  // a and b are two different places
  CHECK(cudaMemcpy(p, &one, sizeof(float), cudaMemcpyHostToDevice));
  plain<<<1, 1>>>(p, q);
  CHECK(cudaGetLastError());
  CHECK(cudaMemcpy(&r[0], q, sizeof(float), cudaMemcpyDeviceToHost));
  promise<<<1, 1>>>(p, q);
  CHECK(cudaGetLastError());
  CHECK(cudaMemcpy(&r[1], q, sizeof(float), cudaMemcpyDeviceToHost));
  printf("two places: plain %g, promise %g\n", r[0], r[1]);

  // a and b are the same place
  CHECK(cudaMemcpy(p, &one, sizeof(float), cudaMemcpyHostToDevice));
  plain<<<1, 1>>>(p, p);
  CHECK(cudaGetLastError());
  CHECK(cudaMemcpy(&r[0], p, sizeof(float), cudaMemcpyDeviceToHost));
  CHECK(cudaMemcpy(p, &one, sizeof(float), cudaMemcpyHostToDevice));
  promise<<<1, 1>>>(p, p);
  CHECK(cudaGetLastError());
  CHECK(cudaMemcpy(&r[1], p, sizeof(float), cudaMemcpyDeviceToHost));
  printf("one place:  plain %g, promise %g\n", r[0], r[1]);

  CHECK(cudaFree(p));
  CHECK(cudaFree(q));
}
