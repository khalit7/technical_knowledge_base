// Lesson 3: 32 threads, one instruction. ReLU with an if and without; then a branch with long arms, on the same numbers in three orders.
// counters: smsp__inst_executed.sum,smsp__thread_inst_executed_per_inst_executed.ratio,sm__cycles_elapsed.max
#include "../kit.h"

__global__ void relu_if(const float* x, float* y, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) { if (x[i] > 0) y[i] = x[i]; else y[i] = 0; }
}
__global__ void relu_max(const float* x, float* y, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) y[i] = fmaxf(x[i], 0);
}
// 500 rounds of multiply-and-add in each arm, with other numbers: the two arms share no instruction. The pragma has both loops written out alike
__global__ void long_arms(const float* x, float* y, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i >= n) return;
  float v = x[i];
  if (v > 0) {
    #pragma unroll 4
    for (int k = 0; k < 500; k++) v = v * 0.99f + 0.01f;
  } else {
    #pragma unroll 4
    for (int k = 0; k < 500; k++) v = v * 0.98f - 0.03f;
  }
  y[i] = v;
}
int main() {
  const int n = 1 << 26;                                    // 67,108,864 numbers
  auto x = numbers(n); std::vector<float> want(n), sorted = x, one = x;
  float *cx = to_card(x), *cy = on_card<float>(n);
  for (int i = 0; i < n; i++) want[i] = x[i] > 0 ? x[i] : 0;
  auto go = [&](auto kernel, float* in) { return [=] { kernel<<<n / 256, 256>>>(in, cy, n); }; };
  go(relu_if, cx)();  LAUNCHED(); answer("ReLU with if", largest_difference(to_host(cy, n), want), "a loop");
  go(relu_max, cx)(); LAUNCHED(); answer("ReLU with fmaxf", largest_difference(to_host(cy, n), want), "a loop");
  report("ReLU with if", card_ms(go(relu_if, cx)), 8.0 * n, n);
  report("ReLU with fmaxf", card_ms(go(relu_max, cx)), 8.0 * n, n);

  const int few = 1 << 20; std::vector<float> first(few);   // the loop checks the first million: 500 rounds each are slow there
  for (int i = 0; i < few; i++) { float v = x[i]; bool p = v > 0; for (int k = 0; k < 500; k++) v = p ? v * 0.99f + 0.01f : v * 0.98f - 0.03f; first[i] = v; }
  go(long_arms, cx)(); LAUNCHED(); answer("long arms, the first 1,048,576", largest_difference(to_host(cy, few), first), "a loop");
  std::partition(sorted.begin(), sorted.end(), [](float v) { return v > 0; });   // positive numbers first: now at most one warp has both signs
  for (auto& v : one) v = std::fabs(v) + 1e-6f;             // and here only positive numbers
  float *cs = to_card(sorted), *co = to_card(one); for (auto& v : one) v = -v; float* cn = to_card(one);
  auto mixed = [&](const std::vector<float>& a) { int m = 0; for (int w = 0; w < n; w += 32) { int p = 0; for (int k = 0; k < 32; k++) p += a[w + k] > 0; m += p > 0 && p < 32; } return m; };
  printf("warps with both signs | %d of %d as the numbers come, %d after sorting by sign\n", mixed(x), n / 32, mixed(sorted));
  report("long arms, signs mixed", card_ms(go(long_arms, cx)), 8.0 * n, 1000.0 * n);
  report("long arms, sorted by sign", card_ms(go(long_arms, cs)), 8.0 * n, 1000.0 * n);
  report("long arms, all negative", card_ms(go(long_arms, cn)), 8.0 * n, 1000.0 * n);
  report("long arms, all positive", card_ms(go(long_arms, co)), 8.0 * n, 1000.0 * n);
}
