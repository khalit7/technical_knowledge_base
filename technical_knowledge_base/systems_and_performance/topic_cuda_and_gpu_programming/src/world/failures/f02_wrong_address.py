"""Lesson 1: addresses in the wrong hands. An address of the processor's memory given to a kernel, one of the card's memory opened by the processor, and an address of nothing."""
import os, subprocess
B = os.environ['BUILD']
open(f'{B}/f02.cu', 'w').write(r'''#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>
__global__ void square(const float* x, float* y, int n) { int i = blockIdx.x * blockDim.x + threadIdx.x; if (i < n) y[i] = x[i] * x[i]; }
int main(int, char** a) {
  const int n = 1 << 24; float *x = (float*)malloc(n * 4L), *cx, *cy, y; for (int i = 0; i < n; i++) x[i] = 1.5f; cudaMalloc(&cx, n * 4L); cudaMalloc(&cy, n * 4L); cudaMemcpy(cx, x, n * 4L, cudaMemcpyHostToDevice);
  if (atoi(a[1]) == 1) {                                         // the processor opens an address of the card
    printf("the processor reads cx[0] ...\n"); fflush(stdout); printf("%g\n", cx[0]); return 0;
  }
  cudaDeviceProp p; cudaGetDeviceProperties(&p, 0); printf("pageableMemoryAccess of this card and system: %d\n", p.pageableMemoryAccess);
  const float* in = atoi(a[1]) == 2 ? x : nullptr;               // the processor's array, or nothing
  for (const float* from : {(const float*)cx, in}) {
    auto t = std::chrono::steady_clock::now(); square<<<n / 256, 256>>>(from, cy, n); cudaError_t launch = cudaGetLastError(), e = cudaDeviceSynchronize();
    double us = std::chrono::duration<double, std::micro>(std::chrono::steady_clock::now() - t).count();
    printf("%s: launch says \"%s\", waiting says %d, \"%s\", %.0f us\n", from == cx ? "address on the card" : from ? "address of the processor" : "address 0", cudaGetErrorString(launch), e, cudaGetErrorString(e), us);
  }
  cudaError_t e = cudaMemcpy(&y, cy, 4, cudaMemcpyDeviceToHost); printf("the copy back says %d, \"%s\"", e, cudaGetErrorString(e)); if (!e) printf(", y[0] = %g", y); printf("\n");
}
''')
subprocess.run(f'nvcc -O3 -arch=sm_120 -std=c++17 {B}/f02.cu -o {B}/f02', shell=True, check=True)
for case, title in ((1, 'the processor opens an address of the card'), (2, "the kernel gets the processor's array"), (3, 'the kernel gets the address 0')):
    r = subprocess.run([f'{B}/f02', str(case)], capture_output=True, text=True); print(f'== {title}\n{r.stdout.strip()}\nexit code {r.returncode}' + (' (segmentation fault)' if r.returncode == -11 else '') + '\n')
