// Lesson 2: which thread does which number? The threads write it down themselves; then scores plus the bias, with a last piece that is not full.
#include "../kit.h"

// every thread notes: thread block, place in it, the number it takes
__global__ void who(int* note) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  note[3 * i] = blockIdx.x; note[3 * i + 1] = threadIdx.x; note[3 * i + 2] = i;
}
// the same for rows and columns
__global__ void who2(int* note, int rows, int cols) {
  int row = blockIdx.y * blockDim.y + threadIdx.y, col = blockIdx.x * blockDim.x + threadIdx.x;
  if (row < rows && col < cols) { int* p = note + 4 * (row * cols + col); p[0] = blockIdx.y; p[1] = blockIdx.x; p[2] = threadIdx.y; p[3] = threadIdx.x; }
}
// one bias for every column: y[row][col] = x[row][col] + bias[col]
__global__ void add_bias(const float* x, const float* bias, float* y, int rows, int cols) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < rows * cols) y[i] = x[i] + bias[i % cols];
}
__global__ void add_bias_2d(const float* x, const float* bias, float* y, int rows, int cols) {
  int row = blockIdx.y * blockDim.y + threadIdx.y, col = blockIdx.x * blockDim.x + threadIdx.x;
  if (row < rows && col < cols) y[row * cols + col] = x[row * cols + col] + bias[col];
}

int main() {
  int* note = on_card<int>(4 * 18);
  who<<<3, 4>>>(note); LAUNCHED();
  auto h = to_host(note, 36);
  printf("10 numbers, 3 thread blocks of 4\nthread block  thread  number\n");
  for (int t = 0; t < 12; t++) printf("%12d  %6d  %s%d%s\n", h[3 * t], h[3 * t + 1], "", h[3 * t + 2], h[3 * t + 2] < 10 ? "" : "  no work");
  who2<<<dim3(2, 2), dim3(4, 2)>>>(note, 3, 6); LAUNCHED();
  h = to_host(note, 72);
  printf("3 rows, 6 columns, 2 x 2 thread blocks of 2 rows x 4 columns. Each cell: thread block (row, column) thread (row, column)\n");
  for (int r = 0; r < 3; r++) { for (int c = 0; c < 6; c++) { int* p = &h[4 * (r * 6 + c)]; printf("(%d,%d)(%d,%d) ", p[0], p[1], p[2], p[3]); } printf("\n"); }

  // one window's scores: 64 characters x 43 scores = 2,752 numbers
  const int rows = 64, cols = 43, n = rows * cols, up = (n + 255) / 256, down = n / 256;
  auto x = numbers(n), b = numbers(cols, 2); std::vector<float> want(n);
  for (int i = 0; i < n; i++) want[i] = x[i] + b[i % cols];
  float *cx = to_card(x), *cb = to_card(b), *cy = on_card<float>(n);
  for (int blocks : {down, up}) {
    CHECK(cudaMemset(cy, 0, n * 4)); add_bias<<<blocks, 256>>>(cx, cb, cy, rows, cols); LAUNCHED();
    auto y = to_host(cy, n); int untouched = 0; for (float v : y) untouched += v == 0;
    printf("%d numbers, %d thread blocks of 256: %d threads, untouched numbers %d, largest difference %.3g\n", n, blocks, blocks * 256, untouched, largest_difference(y, want));
  }
  // the GPT's wide layer: 512 characters x 1,024 numbers, launched by rows and columns
  const int R = 512, C = 1024; auto X = numbers(R * C, 3), B = numbers(C, 4); std::vector<float> W(R * C);
  for (int i = 0; i < R * C; i++) W[i] = X[i] + B[i % C];
  float *cX = to_card(X), *cB = to_card(B), *cY = on_card<float>(R * C);
  add_bias_2d<<<dim3(C / 16, R / 16), dim3(16, 16)>>>(cX, cB, cY, R, C); LAUNCHED();
  printf("512 rows x 1,024 columns, %d x %d thread blocks of 16 x 16\n", R / 16, C / 16);
  answer("scores plus bias, rows and columns", largest_difference(to_host(cY, R * C), W), "a loop");
}
