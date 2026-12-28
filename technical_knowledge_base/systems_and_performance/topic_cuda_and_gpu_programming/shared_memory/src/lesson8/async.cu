// Fetching the next tile in the background (Advanced, A4). Each thread block walks through its own tiles of 256 x 16 bytes; WORK multiply-adds per thread and tile.
#include "../../../src/world/kit.h"
#include <cuda_pipeline.h>
// the ordinary way: fetch, barrier, calculate, barrier
template <int WORK> __global__ void ordinary(const float4* a, float* out, int tiles) {
  __shared__ float4 s[256]; const float4* mine = a + (size_t)blockIdx.x * tiles * 256; int t = threadIdx.x; float sum = 0;
  for (int k = 0; k < tiles; k++) {
    s[t] = mine[k * 256 + t];
    __syncthreads();
    float4 v = s[(t * 7) % 256]; for (int i = 0; i < WORK; i++) sum = fmaf(sum, v.x, v.y);
    __syncthreads();
  }
  out[blockIdx.x * 256 + t] = sum;
}
// two tiles in shared memory: while one is calculated, the next one arrives
template <int WORK> __global__ void ahead(const float4* a, float* out, int tiles) {
  __shared__ float4 s[2][256]; const float4* mine = a + (size_t)blockIdx.x * tiles * 256; int t = threadIdx.x; float sum = 0;
  __pipeline_memcpy_async(&s[0][t], &mine[t], 16); __pipeline_commit();
  for (int k = 0; k < tiles; k++) {
    if (k + 1 < tiles) __pipeline_memcpy_async(&s[(k + 1) % 2][t], &mine[(k + 1) * 256 + t], 16);
    __pipeline_commit(); __pipeline_wait_prior(1);
    __syncthreads();
    float4 v = s[k % 2][(t * 7) % 256]; for (int i = 0; i < WORK; i++) sum = fmaf(sum, v.x, v.y);
    __syncthreads();
  }
  out[blockIdx.x * 256 + t] = sum;
}
template <int WORK> void go(const float4* a, float* o, float* p, int blocks, int tiles) {
  double x = 1e3 * card_ms([&] { ordinary<WORK><<<blocks, 256>>>(a, o, tiles); }), y = 1e3 * card_ms([&] { ahead<WORK><<<blocks, 256>>>(a, p, tiles); });
  std::vector<float> u(blocks * 256), v(blocks * 256); cudaMemcpy(u.data(), o, u.size() * 4, cudaMemcpyDeviceToHost); cudaMemcpy(v.data(), p, v.size() * 4, cudaMemcpyDeviceToHost); int differ = 0; for (size_t i = 0; i < u.size(); i++) differ += u[i] != v[i];
  printf("%d blocks, %d tiles each, %d multiply-adds | ordinary %.1f | ahead %.1f | results that differ %d\n", blocks, tiles, WORK, x, y, differ);
}
int main() {
  const size_t n = 170 * 1024 * 256; float *o = on_card<float>(1360 * 256), *p = on_card<float>(1360 * 256); float4* a; cudaMalloc(&a, n * 16);
  { std::vector<float> h(n * 4); for (size_t i = 0; i < n * 4; i++) h[i] = (i * 7 % 23) / 32.f; cudaMemcpy(a, h.data(), n * 16, cudaMemcpyHostToDevice); }
  go<256>(a, o, p, 170, 1024); go<256>(a, o, p, 1360, 128); go<1>(a, o, p, 1360, 128);
}
