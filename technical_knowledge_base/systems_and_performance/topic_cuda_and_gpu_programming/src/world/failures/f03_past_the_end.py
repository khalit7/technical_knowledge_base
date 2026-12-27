"""Lesson 5: a write past the end of y lands in the next array. CUDA says nothing; the memory checker says nothing either, until it is told to leave space between the arrays."""
import os, subprocess
B = os.environ['BUILD']; KC = os.path.expanduser('~/kb_data/cuda')
open(f'{B}/f03.cu', 'w').write(r'''#include <cstdio>
#include <cuda_runtime.h>
__global__ void ones(float* y) { int i = blockIdx.x * blockDim.x + threadIdx.x; y[i] = 1; }       // WRONG on purpose: no "if (i < n)"
int main() {
  const int n = 1048576; float *y, *z, first; cudaMalloc(&y, n * 4); cudaMalloc(&z, n * 4); cudaMemset(z, 0, n * 4);
  ones<<<n / 256 + 1, 256>>>(y);                                                                  // one thread block too many
  cudaError_t e = cudaDeviceSynchronize(); cudaMemcpy(&first, z, 4, cudaMemcpyDeviceToHost);
  printf("CUDA: %s. z starts %lld bytes after y, y has %d bytes. z[0] was 0 and is now %g\n", cudaGetErrorString(e), (long long)((char*)z - (char*)y), n * 4, first);
}
''')
subprocess.run(f'nvcc -O3 -g -lineinfo -arch=sm_120 {B}/f03.cu -o {B}/f03', shell=True, check=True)
check = f'{KC}/tools/cuda_sanitizer_api/compute-sanitizer/compute-sanitizer'
for title, cmd in (('./f03', f'{B}/f03'), ('compute-sanitizer ./f03', f'{check} {B}/f03'), ('compute-sanitizer --padding 4096 ./f03', f'{check} --padding 4096 --print-limit 1 {B}/f03')):
    lines = [l for l in subprocess.run(cmd, shell=True, capture_output=True, text=True).stdout.splitlines() if 'Host Frame' not in l and 'backtrace' not in l and l.strip('= ')]; print(f'$ {title}'); print('\n'.join(lines[:14]) + '\n')
