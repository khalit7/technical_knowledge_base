// The same formula, x * x + 0.1, on the card and on the processor: the card multiplies and adds with one rounding, the processor (as g++ builds it here) with two.
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <cuda_runtime.h>
__global__ void f(const float* x, float* y, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) y[i] = x[i] * x[i] + 0.1f;
}
int main() {
  const int n = 100000;
  float *x = new float[n], *y = new float[n], *cx, *cy;
  for (int i = 0; i < n; i++) x[i] = 1 + 4 * (rand() / (float)RAND_MAX);
  cudaMalloc(&cx, n * sizeof(float)); cudaMalloc(&cy, n * sizeof(float));
  cudaMemcpy(cx, x, n * sizeof(float), cudaMemcpyHostToDevice);
  f<<<(n + 255) / 256, 256>>>(cx, cy, n);
  if (cudaGetLastError()) printf("the launch failed\n");
  cudaMemcpy(y, cy, n * sizeof(float), cudaMemcpyDeviceToHost);
  int other = 0; double largest = 0, card = 0, processor = 0;
  for (int i = 0; i < n; i++) {
    float mine = x[i] * x[i] + 0.1f; double exact = (double)x[i] * x[i] + 0.1f;
    if (y[i] != mine) other++;
    largest = fmax(largest, fabs((double)y[i] - mine) / mine); card += fabs(y[i] - exact); processor += fabs(mine - exact);
  }
  printf("%d of %d differ, largest relative difference %.2g, mean distance from the exact answer: card %.3g, processor %.3g\n", other, n, largest, card / n, processor / n);
}
