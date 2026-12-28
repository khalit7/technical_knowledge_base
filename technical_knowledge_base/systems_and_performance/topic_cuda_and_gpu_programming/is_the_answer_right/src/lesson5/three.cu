#include <cstdio>
#include <cuda_runtime.h>

__global__ void add(float a, float b, float c, float* out) {
  out[0] = (a + b) + c;
  out[1] = a + (b + c);
}
int main() {
  float *cout, out[2];
  cudaMalloc(&cout, 2 * sizeof(float));
  add<<<1, 1>>>(100000000, 3, 3, cout);
  if (cudaGetLastError()) printf("the launch failed\n");
  cudaMemcpy(out, cout, 2 * sizeof(float), cudaMemcpyDeviceToHost);
  printf("(a + b) + c = %.0f\na + (b + c) = %.0f\n", out[0], out[1]);
}
