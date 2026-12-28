// Section 7 (who is waited for, and which split hangs) and section 1 (+= with one warp, and with one thread for each warp). Start only with a time limit. usage: splits neighbours|warps|halves <blocks> | chain <blocks> | finished | later | race
#include <cstring>
#include "../../../src/world/kit.h"
const int N = 1 << 20;
// WRONG on purpose: the arms of the page's kernel; only the condition differs. split 1: t % 2 == 0, 32: t / 32 % 2 == 0, 128: t < 128
template <int split> __global__ void two_arms(const float* loss, float* out) {
  __shared__ float s[256]; int t = threadIdx.x, i = blockIdx.x * 256 + t;
  if (t / split % 2 == 0) { s[t] = loss[i]; __syncthreads(); out[i] = s[t] + s[t + 1]; }
  else { s[t] = loss[i]; __syncthreads(); out[i] = s[t] - s[t - 1]; }
}
// is a finished thread waited for? The upper half writes, stays busy, raises its flag and ends; thread 0 counts the flags right after its barrier
__global__ void finished(const float* loss, volatile int* flag, long long* cycles, int* seen, int busy) {
  __shared__ volatile float s[256]; int t = threadIdx.x; s[t] = loss[t]; long long start = clock64();
  if (t < 128) { __syncthreads(); float v = s[t + 128]; if (t == 0) { int c = 0; for (int k = 128; k < 256; k++) c += flag[k]; seen[0] = c; if (v > -1) cycles[0] = clock64() - start; } }
  else { while (clock64() - start < busy) { } flag[t] = 1; }
}
// halving with the barrier inside the if, and one more barrier for all behind the loop
__global__ void one_more_later(const float* loss, float* out) {
  __shared__ float s[256]; int t = threadIdx.x, i = blockIdx.x * 256 + t; s[t] = loss[i];
  for (int half = 128; half > 0; half /= 2) if (t < half) { __syncthreads(); s[t] += s[t + half]; }
  if (t == 0) out[blockIdx.x] = s[0];
  __syncthreads(); out[N / 2 + i % 256] = s[t ^ 1];
}
// the chain of section 8 without the last barrier: 255 threads of each block finish at once
__global__ void chain_alone(int* done, int blocks) { int b = blockIdx.x; if (threadIdx.x == 0) { if (b + 1 < blocks) while (atomicAdd(&done[b + 1], 0) == 0) { } atomicAdd(&done[b], 1); } }
__global__ void add_losses(const float* loss, float* sum) { sum[0] += loss[blockIdx.x * blockDim.x + threadIdx.x]; }
int main(int argc, char** argv) {
  std::vector<float> l(N); for (int i = 0; i < N; i++) l[i] = i * 7 % 23 * 0.25f; float *x = to_card(l), *o = on_card<float>(N); const char* w = argv[1]; int blocks = argc > 2 ? atoi(argv[2]) : 4096;
  auto end = [&] { LAUNCHED(); printf("launched, "); fflush(stdout); CHECK(cudaDeviceSynchronize()); };
  auto check = [&](int p) { end(); auto r = to_host(o, N); int bad = 0; for (int i = 0; i < blocks * 256; i++) bad += r[i] != (i % 256 / p % 2 ? l[i] - l[i - 1] : l[i] + l[i + 1]); printf("finished, wrong %d of %d\n", bad, blocks * 256); };
  if (!strcmp(w, "neighbours")) { two_arms<1><<<blocks, 256>>>(x, o); check(1); }
  for (int r = 0; r < 5; r++) {
    if (!strcmp(w, "warps")) { two_arms<32><<<blocks, 256>>>(x, o); check(32); }
    if (!strcmp(w, "halves")) { two_arms<128><<<blocks, 256>>>(x, o); check(128); } }
  if (!strcmp(w, "chain")) { int* d = on_card<int>(blocks); CHECK(cudaMemset(d, 0, blocks * 4)); chain_alone<<<blocks, 256>>>(d, blocks); end(); printf("finished\n"); }
  if (!strcmp(w, "later")) { one_more_later<<<blocks, 256>>>(x, o); end(); printf("finished\n"); }
  if (!strcmp(w, "finished")) { int *f = on_card<int>(256), *s = on_card<int>(1); long long* c = on_card<long long>(1);
    for (int busy : {0, 100000, 1000000}) for (int r = 0; r < 3; r++) { CHECK(cudaMemset(f, 0, 1024)); finished<<<1, 256>>>(x, f, c, s, busy); LAUNCHED(); long long k = to_host(c, 1)[0]; printf("upper half busy for %d cycles: thread 0 is past its barrier after %lld, %d of 128 have finished\n", busy, k, to_host(s, 1)[0]); } }
  if (!strcmp(w, "race")) for (int per : {32, 1}) { int n = per == 1 ? N : 32; int from = per == 1 ? 0 : 100; double right = 0; for (int i = 0; i < n; i++) right += l[from + i]; printf("+= with %d losses, thread blocks of %d (%d warps), right %.2f:", n, per, n / per, right); for (int r = 0; r < 5; r++) { CHECK(cudaMemset(o, 0, 4)); if (per == 1) add_losses<<<N, 1>>>(x, o); else add_losses<<<1, 32>>>(x + from, o); LAUNCHED(); printf(" %.2f", to_host(o, 1)[0]); } printf(" (the first loss is %.2f)\n", l[from]); }
}
