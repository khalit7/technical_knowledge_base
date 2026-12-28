// Section 7: how far does each thread get in a kernel that hangs? The threads write marks into the processor's memory (which the card can reach), and the processor reads them after a second, while the card hangs.
// A mark is written before a barrier ("I am about to go to it") and behind it. Start only with a time limit. usage: marks neighbours|warps|halves|later|light|inside|turn
#include <cstring>
#include <unistd.h>
#include "../../../src/world/kit.h"
#define PLACE __shared__ volatile float s[256]; int t = threadIdx.x
#define MARK(k) { mark[t] = k; __threadfence_system(); }
// the two arms of the lesson, split by (1: neighbours, 32: whole warps, 128: halves); mark 1: before the barrier, 2: behind it
template <int split> __global__ void two_arms(const float* loss, volatile int* mark, volatile float* out) {
  PLACE;
  if (t / split % 2 == 0) { s[t] = loss[t]; MARK(1); __syncthreads(); MARK(2); out[t] = s[t] + s[t + 1]; }
  else { s[t] = loss[t]; MARK(1); __syncthreads(); MARK(2); out[t] = s[t] - s[t - 1]; }
}
// halving with the barrier inside the if and one more barrier for all behind the loop; mark 10 + round: goes to the barrier of this round, 100: goes to the last barrier, 200: behind it
__global__ void one_more_later(const float* loss, volatile int* mark, volatile float* out) {
  PLACE; s[t] = loss[t]; int round = 1;
  for (int half = 128; half > 0; half /= 2, round++) if (t < half) { MARK(10 + round); __syncthreads(); s[t] = s[t] + s[t + half]; }
  MARK(100); __syncthreads(); MARK(200); out[t] = s[t ^ 1];
}
// the same marks without waiting for them to be written (no fence): the compiler then makes no jumps in the loop
__global__ void one_more_later_light(const float* loss, volatile int* mark, volatile float* out) {
  PLACE; s[t] = loss[t]; int round = 1;
  for (int half = 128; half > 0; half /= 2, round++) if (t < half) { mark[t] = 10 + round; __syncthreads(); s[t] = s[t] + s[t + half]; }
  mark[t] = 100; __syncthreads(); mark[t] = 200; out[t] = s[t ^ 1];
}
// the same without the last barrier: a thread whose rounds are over ends
__global__ void inside(const float* loss, volatile int* mark, volatile float* out) {
  PLACE; s[t] = loss[t]; int round = 1;
  for (int half = 128; half > 0; half /= 2, round++) if (t < half) { MARK(10 + round); __syncthreads(); s[t] = s[t] + s[t + half]; }
  MARK(100); if (t == 0) out[0] = s[0];
}
// no barrier: does the second half of a warp get its turn while the first half waits? The even threads look at a flag until the odd ones have set it
__global__ void turn(const float* loss, volatile int* mark, volatile float* out) {
  PLACE; s[t] = 0;
  if (t % 2 == 0) { MARK(1); while (s[t + 1] == 0) { } MARK(2); }
  else { s[t] = 1; MARK(2); }
}
int main(int argc, char** argv) {
  const char* w = argv[1]; std::vector<float> l(256); for (int i = 0; i < 256; i++) l[i] = i * 7 % 23 * 0.25f; float* x = to_card(l);
  int* mark; float* out; CHECK(cudaHostAlloc(&mark, 1024, cudaHostAllocMapped)); CHECK(cudaHostAlloc(&out, 1024, cudaHostAllocMapped)); memset(mark, 0, 1024); memset(out, 0, 1024);
#define GO(k) k<<<1, 256>>>(x, mark, out)
  if (!strcmp(w, "neighbours")) GO(two_arms<1>); if (!strcmp(w, "warps")) GO(two_arms<32>); if (!strcmp(w, "halves")) GO(two_arms<128>);
  if (!strcmp(w, "later")) GO(one_more_later); if (!strcmp(w, "light")) GO(one_more_later_light); if (!strcmp(w, "inside")) GO(inside); if (!strcmp(w, "turn")) GO(turn);
  LAUNCHED(); sleep(1); bool ended = cudaStreamQuery(0) == cudaSuccess; printf("after 1 s: %s; marks:", ended ? "ended" : "still running");
  for (int a = 0; a < 256;) { int step = mark[a] == mark[a + 1] || a == 255 ? 1 : 2, b = a; while (b + step < 256 && mark[b + step] == mark[a] && (step == 1 || mark[b + 1] == mark[a + 1])) b += step; if (step == 1) { printf(" %d to %d: %d;", a, b, mark[a]); a = b + 1; } else { if (b + 1 > 255) b = 254; printf(" %d to %d: even %d, odd %d;", a, b + 1, mark[a], mark[a + 1]); a = b + 2; } }
  printf("\n"); fflush(stdout); if (!ended) _exit(3);
}
