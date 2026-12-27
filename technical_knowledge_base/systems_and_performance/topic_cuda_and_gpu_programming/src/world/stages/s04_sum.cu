// Lesson 4: the sum of the losses. Wrong with a race; right with an atomic addition; right and fast when each thread block first agrees on its own sum.
// counters: dram__bytes_op_read.sum,dram__bytes_op_write.sum,smsp__inst_executed_op_global_red.sum,sm__cycles_elapsed.max
#include "../kit.h"

// WRONG on purpose: many threads read, add and write the same place
__global__ void sum_race(const float* x, float* total, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) *total = *total + x[i];
}
// right: read, add and write become one step that nobody can interrupt
__global__ void sum_atomic(const float* x, float* total, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) atomicAdd(total, x[i]);
}
// right and faster: 256 threads halve their numbers in shared memory until one is left, then only one atomic addition per thread block
__global__ void sum_shared(const float* x, float* total, int n) {
  __shared__ float s[256];
  int t = threadIdx.x, i = blockIdx.x * 256 + t;
  s[t] = i < n ? x[i] : 0;
  for (int half = 128; half > 0; half /= 2) {
    __syncthreads();                                         // wait until everybody has written
    if (t < half) s[t] += s[t + half];
  }
  if (t == 0) atomicAdd(total, s[0]);
}

using Kernel = void(const float*, float*, int);
float run(Kernel* kernel, const float* x, float* total, int n) {
  CHECK(cudaMemset(total, 0, 4)); kernel<<<(n + 255) / 256, 256>>>(x, total, n); LAUNCHED(); return to_host(total, 1)[0];
}

int main() {
  // whole numbers first, so that right means exactly right: losses of 0, 1, 2 or 3
  for (int n : {512, 1 << 20}) {
    auto x = numbers(n, 5, 0, 4); long want = 0; for (auto& v : x) want += v = floorf(v);
    float *cx = to_card(x), *total = on_card<float>(1);
    printf("%d losses, true sum %ld\n  race, five launches:", n, want);
    for (int r = 0; r < 5; r++) printf(" %.0f", run(sum_race, cx, total, n));
    printf("\n  atomic %.0f, shared memory %.0f\n", run(sum_atomic, cx, total, n), run(sum_shared, cx, total, n));
  }
  // with fractions the order of the additions changes the last digits
  const int n = 1 << 27; auto x = numbers(n, 6, 0, 4); double want = 0; for (float v : x) want += v;
  float *cx = to_card(x), *total = on_card<float>(1);
  printf("%d losses with fractions, sum in 64 bit %.4f\n  atomic, three launches:", n, want);
  for (int r = 0; r < 3; r++) printf(" %.4f", run(sum_atomic, cx, total, n));
  printf("\n  shared memory, three launches:");
  for (int r = 0; r < 3; r++) printf(" %.4f", run(sum_shared, cx, total, n));
  printf("\n");
  report("one atomic addition per number", card_ms([&] { sum_atomic<<<n / 256, 256>>>(cx, total, n); }), 4.0 * n, n);   // 21 launches of about 0.16 s
  report("halving in shared memory, one per block", card_ms([&] { sum_shared<<<n / 256, 256>>>(cx, total, n); }), 4.0 * n, n);
}
