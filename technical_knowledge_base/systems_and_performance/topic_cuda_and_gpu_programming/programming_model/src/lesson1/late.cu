// Section 7 and 8: who hears of a kernel's failure? The first launch gets address 0. Then nothing waits for the card; a correct launch follows, and only the question is asked.
// ./late 0: that. ./late 1: more memory than the card has. ./late 2: the two questions with plain ifs, as in section 7.
// ./late 3: as 0, but the second kernel writes into memory of the processor that both may open (cudaMallocHost), so that we can look after the error whether it ran. ./late 4: the same with a right first launch.
// ./late 5: as 0 without the pause; then a call that waits.
#include <cstdio>
#include <cstdlib>
#include <unistd.h>
#include <cuda_runtime.h>

__global__ void square(const float* x, float* y, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) y[i] = x[i] * x[i];
}

int main(int, char** arg) {
  const int n = 1000, what = atoi(arg[1]);
  float *cx, *cy;
  if (what == 1) { printf("cudaMalloc of 100 GB: %s\n", cudaGetErrorString(cudaMalloc(&cx, 100000000000))); return 0; }
  if (cudaMalloc(&cx, n * sizeof(float)) != 0) printf("cudaMalloc failed\n");
  if (cudaMalloc(&cy, n * sizeof(float)) != 0) printf("cudaMalloc failed\n");
  if (what == 2) {
    square<<<4, 256>>>(cx, cy, n);
    if (cudaGetLastError() != 0) printf("the launch failed\n");
    printf("end\n"); return 0;
  }
  if (what >= 3) {
    float x[n], *shared;
    for (int i = 0; i < n; i++) x[i] = i * 0.5f;
    cudaMemcpy(cx, x, n * sizeof(float), cudaMemcpyHostToDevice);
    cudaMallocHost(&shared, n * sizeof(float));
    for (int i = 0; i < n; i++) shared[i] = -1;
    square<<<4, 256>>>(what == 4 ? cx : nullptr, cy, n);
    printf("asked after the first launch:         %s\n", cudaGetErrorString(cudaGetLastError()));
    if (what != 5) usleep(200000);
    square<<<4, 256>>>(cx, shared, n);
    printf("asked after the next, correct launch: %s\n", cudaGetErrorString(cudaGetLastError()));
    if (what == 5) printf("cudaDeviceSynchronize:                %s\n", cudaGetErrorString(cudaDeviceSynchronize()));
    usleep(200000);
    printf("number 5 of the second kernel:        %g (-1 was there before)\n", shared[5]);
    return 0;
  }
  square<<<4, 256>>>(nullptr, cy, n);
  printf("asked after the wrong launch:         %s\n", cudaGetErrorString(cudaGetLastError()));
  usleep(200000);   // only the processor pauses; it does not wait for the card
  square<<<4, 256>>>(cx, cy, n);
  printf("asked after the next, correct launch: %s\n", cudaGetErrorString(cudaGetLastError()));
}
