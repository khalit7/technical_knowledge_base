// Lesson 0: one million squares, first with a loop on the processor, then with a kernel on the card.
// counters: dram__bytes_op_read.sum,dram__bytes_op_write.sum,smsp__inst_executed.sum,smsp__thread_inst_executed_per_inst_executed.ratio
#include "../kit.h"

__global__ void square(const float* x, float* y, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;      // my number
  if (i < n) y[i] = x[i] * x[i];                      // my one calculation
}

int main() {
  const int n = 1000000;
  std::vector<float> x = numbers(n), y(n);
  double loop = host_ms([&] { for (int i = 0; i < n; i++) y[i] = x[i] * x[i]; }, 21);

  float *cx = to_card(x), *cy = on_card<float>(n);
  auto launch = [&] { square<<<(n + 255) / 256, 256>>>(cx, cy, n); };
  launch(); LAUNCHED();
  answer("square, 1,000,000 numbers", largest_difference(to_host(cy, n), y), "the loop");
  printf("launch | %d thread blocks of 256 = %d threads, %d without work\n", (n + 255) / 256, (n + 255) / 256 * 256, (n + 255) / 256 * 256 - n);

  report_plain("the loop on one processor core", loop);
  report("the kernel, numbers already on the card", card_ms(launch), 8.0 * n, n);
  double whole = host_ms([&] {
    CHECK(cudaMemcpy(cx, x.data(), n * 4, cudaMemcpyHostToDevice)); launch(); CHECK(cudaMemcpy(y.data(), cy, n * 4, cudaMemcpyDeviceToHost)); }, 21);
  report_plain("copy there, kernel, copy back", whole);
}
