#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>

#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

// each thread block makes its own sum, then adds it once
__global__ void add_losses(const float* loss, float* sum, int n) {
  __shared__ float s[256];
  int t = threadIdx.x;
  int i = blockIdx.x * blockDim.x + t;
  s[t] = i < n ? loss[i] : 0;
  for (int half = 128; half > 0; half /= 2) {
    __syncthreads();
    if (t < half) s[t] += s[t + half];
  }
  if (t == 0) atomicAdd(&sum[0], s[0]);
}

int main() {
  const int n = 1048576;
  static float loss[n];
  float sum[1] = {0}, right = 0;
  for (int i = 0; i < n; i++) {
    loss[i] = i * 7 % 23 * 0.25f;
    right += loss[i];
  }

  float *closs, *csum;
  CHECK(cudaMalloc(&closs, n * sizeof(float)));
  CHECK(cudaMalloc(&csum, sizeof(float)));
  CHECK(cudaMemcpy(closs, loss, n * sizeof(float), cudaMemcpyHostToDevice));
  CHECK(cudaMemcpy(csum, sum, sizeof(float), cudaMemcpyHostToDevice));
  add_losses<<<(n + 255) / 256, 256>>>(closs, csum, n);
  CHECK(cudaGetLastError());
  CHECK(cudaMemcpy(sum, csum, sizeof(float), cudaMemcpyDeviceToHost));

  printf("sum %.2f, mean loss %.6f   (right: %.2f, %.6f)\n", sum[0], sum[0] / n, right, right / n);
  CHECK(cudaFree(closs));
  CHECK(cudaFree(csum));
}
