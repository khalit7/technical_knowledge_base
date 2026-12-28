// the sum of all losses: inside each thread, each warp, each thread block, then the total
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>

#define CHECK(call) \
  if (cudaError_t e = (call)) { \
    printf("%s: %s\n", #call, cudaGetErrorString(e)); \
    exit(1); \
  }

// the sum over the 32 lanes of a warp; every lane gets it
__device__ float warp_sum(float v) {
  for (int d = 16; d > 0; d /= 2)
    v += __shfl_xor_sync(0xffffffff, v, d);
  return v;
}

__global__ void add_losses(const float* loss, float* sum, int n) {
  __shared__ float s[32];  // room for 32 warps, the most a block has
  int warp = threadIdx.x / 32, lane = threadIdx.x % 32;
  long long all = (long long)gridDim.x * blockDim.x;  // threads

  // each thread
  float v = 0;
  long long first = blockIdx.x * blockDim.x + threadIdx.x;
  for (long long i = first; i < n; i += all) v += loss[i];

  // each warp
  v = warp_sum(v);

  // each thread block
  if (lane == 0) s[warp] = v;
  __syncthreads();
  if (warp == 0) {
    v = 0;
    if (lane < blockDim.x / 32) v = s[lane];  // lane 5: warp 5's sum
    v = warp_sum(v);
    if (lane == 0) atomicAdd(&sum[0], v);  // the total
  }
}

int smaller(const void* a, const void* b) {
  return *(float*)a < *(float*)b ? -1 : 1;
}

int main() {
  const int n = 134217728;
  float* loss = new float[n];
  double right = 0;
  for (int i = 0; i < n; i++) {
    loss[i] = i * 7 % 23 * 0.25f;
    right += loss[i];
  }
  float *closs, *csum, sum;
  CHECK(cudaMalloc(&closs, n * sizeof(float)));
  CHECK(cudaMalloc(&csum, sizeof(float)));
  CHECK(cudaMemcpy(closs, loss, n * sizeof(float), cudaMemcpyHostToDevice));

  cudaEvent_t before, after;
  CHECK(cudaEventCreate(&before));
  CHECK(cudaEventCreate(&after));
  printf("right: %.0f\n", right);
  for (int blocks = 524288; blocks >= 128; blocks /= 4) {
    float ms[121];
    for (int k = 0; k < 121; k++) {
      CHECK(cudaMemset(csum, 0, sizeof(float)));
      CHECK(cudaEventRecord(before));
      add_losses<<<blocks, 256>>>(closs, csum, n);
      CHECK(cudaGetLastError());
      CHECK(cudaEventRecord(after));
      CHECK(cudaEventSynchronize(after));
      CHECK(cudaEventElapsedTime(&ms[k], before, after));
    }
    qsort(ms + 100, 21, sizeof(float), smaller);
    CHECK(cudaMemcpy(&sum, csum, sizeof(float), cudaMemcpyDeviceToHost));
    printf("%6d thread blocks: sum %.0f, %.0f us\n", blocks, sum, ms[110] * 1000);
  }
}
