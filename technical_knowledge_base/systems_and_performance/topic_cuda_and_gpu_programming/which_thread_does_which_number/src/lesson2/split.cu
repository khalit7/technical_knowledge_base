// Section 9: the same table plus the same bias, launched in different thread blocks. First the answer (bit for bit against a loop), then the time: median of 21 launches.
#include <cstring>
#include "../../../src/world/kit.h"
__global__ void add_bias(const float* x, const float* bias, float* y, int rows, int cols) {
  int row = blockIdx.y * blockDim.y + threadIdx.y;
  int col = blockIdx.x * blockDim.x + threadIdx.x;
  if (row < rows && col < cols) y[row * cols + col] = x[row * cols + col] + bias[col];
}
__global__ void add_bias_row(const float* x, const float* bias, float* y, int n, int cols) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) y[i] = x[i] + bias[i % cols];
}
// the same with an index and a count of 64 bits: what do they cost?
__global__ void add_bias_row64(const float* x, const float* bias, float* y, long long n, int cols) {
  long long i = (long long)blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) y[i] = x[i] + bias[i % cols];
}
__global__ void nothing() {}
int main() {
  const int cols = 1024, rows = 262144, n = rows * cols; auto x = numbers(n), b = numbers(cols, 2); std::vector<float> want(n);
  for (int i = 0; i < n; i++) want[i] = x[i] + b[i % cols];
  float *cx = to_card(x), *cb = to_card(b), *cy = on_card<float>(n);
  auto wide = [&] { add_bias_row64<<<(n + 255) / 256, 256>>>(cx, cb, cy, n, cols); }; CHECK(cudaMemset(cy, 0, n * 4ul)); wide(); LAUNCHED(); auto r64 = to_host(cy, n);
  printf("one index of 64 bits | thread block 1 x 256 | thread blocks 1048576 | same as the loop: %s | median of 21 %.0f us\n", !memcmp(r64.data(), want.data(), n * 4ul) ? "yes" : "NO", card_ms(wide) * 1e3);
  for (int per : {32, 256}) printf("a kernel that does nothing | thread block 1 x %d | thread blocks %d | median of 21 %.0f us\n", per, n / per, card_ms([&] { nothing<<<n / per, per>>>(); }) * 1e3);
  int S[][2] = {{1, 32}, {1, 64}, {1, 128}, {1, 256}, {1, 512}, {1, 1024}, {8, 32}, {16, 16}, {32, 8}, {256, 1}};     // rows x columns of a thread block
  for (int kind = 0; kind < 2; kind++) for (auto& s : S) {
    if (kind == 0 && s[0] > 1) continue; int per = s[0] * s[1]; dim3 grid((cols + s[1] - 1) / s[1], (rows + s[0] - 1) / s[0]), block(s[1], s[0]);
    if (grid.y > 65535 && kind == 1) continue;
    auto go = [&] { if (kind == 0) add_bias_row<<<(n + per - 1) / per, per>>>(cx, cb, cy, n, cols); else add_bias<<<grid, block>>>(cx, cb, cy, rows, cols); };
    CHECK(cudaMemset(cy, 0, n * 4ul)); go(); LAUNCHED(); auto y = to_host(cy, n); bool same = !memcmp(y.data(), want.data(), n * 4ul);
    printf("%s | thread block %d x %d | thread blocks %d | same as the loop: %s | median of 21 %.0f us\n", kind ? "rows and columns" : "one index", s[0], s[1], kind ? (int)(grid.x * grid.y) : (n + per - 1) / per, same ? "yes" : "NO", card_ms(go) * 1e3);
  }
}
