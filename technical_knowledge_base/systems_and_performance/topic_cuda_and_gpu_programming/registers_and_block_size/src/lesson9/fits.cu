// How many thread blocks are on one SM at once? Counted on the card, and compared with NVIDIA's own function.
// Each thread block adds 1 to the counter of its SM when it starts, notes the largest value seen, stays for 300,000 cycles, and takes the 1 away again. K: numbers that a thread has to keep meanwhile (so: registers).
// The barrier keeps all threads of the thread block alive until then: room of finished warps can be given away earlier. 5,100 thread blocks: far more than fit.
#include "../../../src/world/kit.h"
extern __shared__ float room[];
template <int K> __global__ void stay(const float* x, float* y, int* now, int* most, int* seen) {
  unsigned sm; asm("mov.u32 %0, %%smid;" : "=r"(sm));
  float v[K];
  #pragma unroll
  for (int k = 0; k < K; k++) v[k] = x[k * 64 + threadIdx.x];
  if (threadIdx.x == 0) { int c = atomicAdd(&now[sm], 1) + 1; atomicMax(&most[sm], c); atomicAdd(&seen[sm], 1); }
  long long t0 = clock64(); while (clock64() - t0 < 300000) ;
  __syncthreads();
  if (threadIdx.x == 0) atomicSub(&now[sm], 1);
  __syncthreads();
  #pragma unroll
  for (int r = 0; r < 2; r++)
    #pragma unroll
    for (int k = 0; k < K; k++) v[k] = v[k] * v[(k + 1) % K] + 0.5f;
  float s = 0;
  #pragma unroll
  for (int k = 0; k < K; k++) s += v[k];
  if (s == 12345) y[0] = s + room[threadIdx.x % 4];
}

int *now, *most, *seen; float *x, *y; int bad = 0, cases = 0;
template <int K> void go() { auto k = stay<K>; cudaFuncAttributes q; CHECK(cudaFuncGetAttributes(&q, k)); CHECK(cudaFuncSetAttribute(k, cudaFuncAttributeMaxDynamicSharedMemorySize, 101376));
  for (int t : {32, 64, 96, 128, 256, 384, 512, 768, 1024}) for (int s : {0, 2048, 7168, 16384, 32768, 49152, 101376}) {
    int fit = -1; cudaOccupancyMaxActiveBlocksPerMultiprocessor(&fit, k, t, s); cudaGetLastError();
    cudaMemset(now, 0, 1024); cudaMemset(most, 0, 1024); cudaMemset(seen, 0, 1024);
    stay<K><<<170 * 30, t, s>>>(x, y, now, most, seen); cudaError_t e = cudaGetLastError(); CHECK(cudaDeviceSynchronize());
    auto m = to_host(most, 256), a = to_host(seen, 256); int hi = 0, lo = 99, sms = 0; for (int i = 0; i < 256; i++) if (a[i]) { sms++; hi = std::max(hi, m[i]); lo = std::min(lo, m[i]); }
    cases++; if (e ? fit > 0 : hi != fit) bad++;
    printf("%d registers, %d threads, %d bytes | NVIDIA's function %d | seen at once: %d to %d on %d SMs | %s\n", q.numRegs, t, s, fit, sms ? lo : 0, hi, sms, cudaGetErrorString(e)); } }
int main() { now = on_card<int>(256); most = on_card<int>(256); seen = on_card<int>(256); x = to_card(numbers(1 << 20)); y = on_card<float>(4);
  go<4>(); go<40>(); go<64>(); go<100>(); go<128>(); go<180>(); printf("cases %d, different %d\n", cases, bad); }
