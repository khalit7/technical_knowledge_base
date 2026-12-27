// Lesson 10: three kernels that are slow, each for one cause that a stopwatch cannot name, and the cure of each.
// counters: dram__bytes_op_read.sum,l1tex__average_t_sectors_per_request_pipe_lsu_mem_global_op_ld.ratio,smsp__thread_inst_executed_per_inst_executed.ratio,smsp__inst_executed_pipe_fp64.sum
#include "../kit.h"
#include <numeric>

// A. fetches through a list: y[i] = x[list[i]]. The list is either mixed up or in order.
__global__ void fetch(const float* x, const int* list, float* y, int n) { int i = blockIdx.x * blockDim.x + threadIdx.x; if (i < n) y[i] = x[list[i]]; }
// B. a different number of rounds per number: a warp works as long as its longest lane.
__global__ void rounds(const float* x, const int* count, float* y, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x; if (i >= n) return;
  float v = x[i]; for (int k = count[i]; k > 0; k--) v = v * 0.99f + 0.01f; y[i] = v;
}
// C. a missing f: 0.99 is a 64-bit number in C++, so the whole line is calculated in 64 bit.
__global__ void missing_f(const float* x, float* y, int n) { int i = blockIdx.x * blockDim.x + threadIdx.x; if (i < n) { float v = x[i]; for (int k = 0; k < 32; k++) v = v * 0.99  + 0.01;  y[i] = v; } }
__global__ void with_f(const float* x, float* y, int n)    { int i = blockIdx.x * blockDim.x + threadIdx.x; if (i < n) { float v = x[i]; for (int k = 0; k < 32; k++) v = v * 0.99f + 0.01f; y[i] = v; } }

int main() {
  const int n = 1 << 27; auto h = numbers(n); float *x = to_card(h), *y = on_card<float>(n);
  std::vector<int> order(n), mixed(n); std::iota(order.begin(), order.end(), 0);
  for (long i = 0; i < n; i++) mixed[i] = (int)((i * 40503001L + 12345) & (n - 1));            // an odd factor: every place comes exactly once
  auto go = [&](auto k, auto*... a) { return [=] { k<<<n / 256, 256>>>(a..., y, n); }; };
  {
    int *co = to_card(order), *cm = to_card(mixed); std::vector<float> w(n); for (int i = 0; i < n; i++) w[i] = h[mixed[i]];
    go(fetch, x, cm)(); LAUNCHED(); answer("A, mixed list", largest_difference(to_host(y, n), w), "a loop");
    report("A slow: the list is mixed", card_ms(go(fetch, x, cm)), 12.0 * n, 0);
    report("A cured: the list is in order", card_ms(go(fetch, x, co)), 12.0 * n, 0);
    cudaFree(co); cudaFree(cm);
  }
  {
    std::mt19937 g(7); std::vector<int> c(n); double all = 0; for (auto& v : c) { v = g() % 32 == 0 ? 2048 : 8; all += v; }   // one in 32 needs 2,048 rounds, the others 8
    int* cc = to_card(c); go(rounds, x, cc)(); LAUNCHED();
    std::vector<float> w(1 << 20); for (size_t i = 0; i < w.size(); i++) { float v = h[i]; for (int k = c[i]; k > 0; k--) v = v * 0.99f + 0.01f; w[i] = v; }
    answer("B, the first 1,048,576", largest_difference(to_host(y, w.size()), w), "a loop");
    report("B slow: long and short rounds mixed", card_ms(go(rounds, x, cc)), 12.0 * n, 2 * all);
    std::sort(c.begin(), c.end()); int* cs = to_card(c);
    report("B cured: sorted by the number of rounds", card_ms(go(rounds, x, cs)), 12.0 * n, 2 * all);
    cudaFree(cc); cudaFree(cs);
  }
  go(missing_f, x)(); LAUNCHED(); auto a = to_host(y, n); go(with_f, x)(); LAUNCHED(); answer("C, with f", largest_difference(to_host(y, n), a), "the kernel without f");
  report("C slow: 0.99 without f", card_ms(go(missing_f, x)), 8.0 * n, 64.0 * n);
  report("C cured: 0.99f", card_ms(go(with_f, x)), 8.0 * n, 64.0 * n);
}
