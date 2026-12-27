// Sections 1, 2, 4, 5, 6 and 7: every thread writes down its numbers and what it did. The small tables of the page.
#include "../../../src/world/kit.h"
__global__ void add100(const float* x, float* y, int* note, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  note[2 * i] = blockIdx.x; note[2 * i + 1] = threadIdx.x;
  if (i < n) y[i] = x[i] + 100;
}
// the table of 3 rows and 6 columns: every thread notes its row, column and place; seven int per thread
__global__ void who2(int* note, int rows, int cols) {
  int row = blockIdx.y * blockDim.y + threadIdx.y, col = blockIdx.x * blockDim.x + threadIdx.x;
  int* p = note + 7 * (row * gridDim.x * blockDim.x + col); p[0] = blockIdx.y; p[1] = blockIdx.x; p[2] = threadIdx.y; p[3] = threadIdx.x; p[4] = row; p[5] = col; p[6] = row * cols + col;
}
__global__ void add_bias(const float* x, const float* bias, float* y, int rows, int cols, bool right) {
  int row = blockIdx.y * blockDim.y + threadIdx.y, col = blockIdx.x * blockDim.x + threadIdx.x, i = row * cols + col;
  if (right ? row < rows && col < cols : i < rows * cols) y[i] = x[i] + bias[col];
}
__global__ void three(const float* x, const float* bias, float* y, int* note, int W, int T, int C) {
  int i = blockIdx.x * blockDim.x + threadIdx.x; if (i >= W * T * C) return;
  int c = i % C, row = i / C, t = row % T, w = row / T; note[3 * i] = w; note[3 * i + 1] = t; note[3 * i + 2] = c; y[i] = x[i] + bias[c];
}
int main() {
  std::vector<float> x = {1.5f, -2, 3, 0.5f, -4, 5, 2.5f, -1, 6, -3.5f}; float *cx = to_card(x), *cy = on_card<float>(10); int* note = on_card<int>(7 * 32);
  add100<<<3, 4>>>(cx, cy, note, 10); LAUNCHED(); auto y = to_host(cy, 10); auto h = to_host(note, 24);
  printf("== ten\n"); for (int i = 0; i < 12; i++) { printf("thread block %d, thread %d: number %d", h[2*i], h[2*i+1], i); if (i < 10) printf(", %g becomes %g\n", x[i], y[i]); else printf(", no work\n"); }
  who2<<<dim3(2, 2), dim3(4, 2)>>>(note, 3, 6); LAUNCHED(); h = to_host(note, 7 * 32);
  printf("== rectangle\n"); for (int t = 0; t < 32; t++) { int* p = &h[7 * t]; printf("%d %d %d %d %d %d %d\n", p[0], p[1], p[2], p[3], p[4], p[5], p[6]); }
  std::vector<float> s(18), b(6); for (int i = 0; i < 18; i++) s[i] = i; for (int c = 0; c < 6; c++) b[c] = 1000 * (c + 1);
  float *cs = to_card(s), *cb = to_card(b), *cr = on_card<float>(18);
  printf("== small\n"); for (bool right : {false, true}) { add_bias<<<dim3(2, 2), dim3(4, 2)>>>(cs, cb, cr, 3, 6, right); LAUNCHED(); auto r = to_host(cr, 18); printf("%s:", right ? "two tests" : "one test"); for (float v : r) printf(" %g", v); printf("\n"); }
  int allright = 0, k20 = 0; for (; k20 < 100; k20++) { CHECK(cudaMemset(cr, 0, 72)); add_bias<<<dim3(2, 2), dim3(4, 2)>>>(cs, cb, cr, 3, 6, false); LAUNCHED(); auto r = to_host(cr, 18); bool ok = true; for (int i = 0; i < 18; i++) ok &= r[i] == s[i] + b[i % 6]; allright += ok; }
  printf("one test, %d launches: %d with 18 right results\n", k20, allright);
  const int W = 8, T = 64, C = 43, n = W * T * C; std::vector<float> X(n), B(C), want(n); for (int i = 0; i < n; i++) X[i] = i; for (int c = 0; c < C; c++) B[c] = 1000 * (c + 1);
  int k = 0; for (int w = 0; w < W; w++) for (int t = 0; t < T; t++) for (int c = 0; c < C; c++, k++) want[k] = X[k] + B[c];
  float* cY = on_card<float>(n); int* cn = on_card<int>(3 * n); three<<<(n + 255) / 256, 256>>>(to_card(X), to_card(B), cY, cn, W, T, C); LAUNCHED(); auto N = to_host(cn, 3 * n);
  printf("== three\n%d x %d x %d = %d numbers, %d thread blocks of 256, largest difference to three loops %g\n", W, T, C, n, (n + 255) / 256, largest_difference(to_host(cY, n), want)); for (int i : {1000, 5939, n - 1}) printf("number %d: thread block %d, thread %d; window %d, character %d, column %d\n", i, i / 256, i % 256, N[3*i], N[3*i+1], N[3*i+2]);
}
