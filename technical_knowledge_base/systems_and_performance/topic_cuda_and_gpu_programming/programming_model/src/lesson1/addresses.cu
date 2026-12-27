// Sections 2 and 3: what stands in a pointer.
#include <cstdio>
#include <cuda_runtime.h>

int main() {
  const int n = 1000;
  float x[n];
  for (int i = 0; i < n; i++) x[i] = i * 0.5f;

  float *p = x;                                  // the address of the first number
  for (int i = 0; i < 6; i++) printf("p + %d   %p   %g\n", i, p + i, p[i]);

  float *cx;
  cudaMalloc(&cx, n * sizeof(float));
  printf("cx      %p\n", cx);
  printf("cx + 5  %p\n", cx + 5);
  cudaFree(cx);
}
