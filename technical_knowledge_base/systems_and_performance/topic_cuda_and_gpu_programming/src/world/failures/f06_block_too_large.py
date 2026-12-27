"""Lessons 1, 4 and 8: a thread block with too many threads, and one that asks for too much shared memory. Same short error; the log names the cause."""
import os, re, subprocess
B = os.environ['BUILD']
open(f'{B}/f06.cu', 'w').write(r'''#include <cstdio>
#include <cuda_runtime.h>
__global__ void nothing(float* y) { y[threadIdx.x] = 1; }
__global__ void uses_shared(float* y) { extern __shared__ float s[]; s[threadIdx.x] = 1; y[threadIdx.x] = s[threadIdx.x]; }
int main() {
  float* y; cudaMalloc(&y, 65536);
  nothing<<<1, 2048>>>(y);            cudaError_t e = cudaGetLastError(); printf("2,048 threads in a block: %d, %s\n", e, cudaGetErrorString(e));
  uses_shared<<<1, 256, 200000>>>(y); e = cudaGetLastError();             printf("200,000 bytes of shared memory: %d, %s\n", e, cudaGetErrorString(e));
}
''')
subprocess.run(f'nvcc -O3 -arch=sm_120 {B}/f06.cu -o {B}/f06', shell=True, check=True)
print('$ ./f06\n' + subprocess.run(f'{B}/f06', capture_output=True, text=True).stdout)
r = subprocess.run(f'{B}/f06', capture_output=True, text=True, env=dict(os.environ, CUDA_LOG_FILE='stdout')).stdout
print('$ CUDA_LOG_FILE=stdout ./f06\n' + re.sub(r'\[\d+:\d+:[\d.]+\]\[\d+\]', '[time][process]', r))
