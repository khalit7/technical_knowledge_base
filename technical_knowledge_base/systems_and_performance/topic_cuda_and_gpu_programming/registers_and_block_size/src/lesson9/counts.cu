// One launch of each case for the profiler: the squares in six shapes. ncu gives the counters.
#include "../../../src/world/kit.h"
#undef CHECK
#define main page_main
#include "launch_shapes.cu"
#undef main
int main() { const int n = 1 << 28; float *x = on_card<float>(n), *y = on_card<float>(n); fill<<<n / 256, 256>>>(x, n); CHECK(cudaDeviceSynchronize());
  int S[][2] = {{170, 32}, {170, 256}, {340, 256}, {170, 1024}, {1020, 256}, {1 << 20, 256}, {1 << 23, 32}};
  for (auto& s : S) { square_all<<<s[0], s[1]>>>(x, y, n); LAUNCHED(); CHECK(cudaDeviceSynchronize()); } }
