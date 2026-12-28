// The live box of the lesson: one warp, one read, in every setting of the box. For the profiler: it counts the pieces of 32 bytes that the read asks for.
// thread t of the warp reads row t / wide, column (t % wide) * step of a table with cols columns
#include "../../../src/world/kit.h"
__global__ void read_once(const float* x, float* never, int cols, int wide, int step) {
  int t = threadIdx.x;
  float v = x[t / wide * cols + t % wide * step];
  if (v == 7.5f) never[t] = v;                     // never true, but the compiler has to keep the read
}
int main() {
  float *x = on_card<float>(1 << 20), *y = on_card<float>(32); CHECK(cudaMemset(x, 0, 4 << 20));
  for (int cols : {4, 8, 43, 256, 1024}) for (int wide : {1, 4, 8, 16, 32}) for (int step : {1, 2, 4, 8, 16}) {
    if ((wide - 1) * step >= cols || (wide == 1 && step > 1)) continue;
    read_once<<<1, 32>>>(x, y, cols, wide, step); LAUNCHED(); CHECK(cudaDeviceSynchronize());
    printf("setting %d %d %d\n", cols, wide, step);
  }
}
