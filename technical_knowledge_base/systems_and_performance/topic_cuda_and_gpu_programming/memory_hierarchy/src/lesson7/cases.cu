// All other kernels of the lesson, each answer checked against the processor before it is timed. usage: cases <group>; KIT_ONCE=1 (for the profiler): one launch each.
// Prints: group | case | largest difference | time in µs (the middle of 21 launches between two events, after 0.2 s of warming up)
#include "../../../src/world/kit.h"
#include <cstring>
#include <string>
#include <numeric>
#define I (blockIdx.x * blockDim.x + threadIdx.x)

// n numbers read, only every apart-th place of a larger array
__global__ void every(const float* x, float* y, int n, int apart) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) y[i] = x[(size_t)i * apart];
}
__global__ void sum_columns(const float* x, float* out, int rows, int cols) { int col = I; if (col < cols) { float s = 0; for (int row = 0; row < rows; row++) s += x[row * cols + col]; out[col] = s; } }
__global__ void sum_rows(const float* x, float* out, int rows, int cols) { int row = I; if (row < rows) { float s = 0; for (int col = 0; col < cols; col++) s += x[row * cols + col]; out[row] = s; } }
// points: x, y, z packed; in three arrays; packed with an empty fourth place
__global__ void packed_all(const float* p, float* out, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) out[i] = p[3 * i] + p[3 * i + 1] + p[3 * i + 2];
}
__global__ void arrays_all(const float* x, const float* y, const float* z, float* out, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) out[i] = x[i] + y[i] + z[i];
}
__global__ void packed_one(const float* p, float* out, int n) { int i = I; if (i < n) out[i] = p[3 * i]; }
__global__ void arrays_one(const float* x, float* out, int n) { int i = I; if (i < n) out[i] = x[i]; }
__global__ void four_all(const float4* p, float* out, int n) { int i = I; if (i < n) { float4 q = p[i]; out[i] = q.x + q.y + q.z; } }
__global__ void four_one(const float4* p, float* out, int n) { int i = I; if (i < n) out[i] = p[i].x; }
// embedding: row number token[k] of the table becomes row k of the result
__global__ void look_up(const float* table, const int* token, float* out, int n, int width) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) {
    int row = i / width, col = i % width;
    out[i] = table[(size_t)token[row] * width + col];
  }
}
// x plus b, where b has strides of its own: stride_row = 0 is a stretched tensor
__global__ void add(const float* x, const float* b, float* y, int rows, int cols, int stride_row, int stride_col) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  int row = i / cols, col = i % cols;
  if (i < rows * cols) y[i] = x[i] + b[row * stride_row + col * stride_col];
}
// lesson 2's kernel for tables
__global__ void add_bias(const float* x, const float* bias, float* y, int rows, int cols) {
  int row = blockIdx.y * blockDim.y + threadIdx.y;
  int col = blockIdx.x * blockDim.x + threadIdx.x;
  if (row < rows && col < cols) y[row * cols + col] = x[row * cols + col] + bias[col];
}
__global__ void add_bias_row(const float* x, const float* bias, float* y, int n, int cols) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) y[i] = x[i] + bias[i % cols];
}
// a table turned over: cell (row, col) of the result is cell (col, row) of the input
__global__ void turn(const float* x, float* y, int rows, int cols) { int i = I, row = i / cols, col = i % cols; if (i < rows * cols) y[i] = x[col * rows + row]; }

const char* G; bool once = getenv("KIT_ONCE");
template <class F> void show(const std::string& name, double wrong, F f) { double t = card_ms(f) * 1e3; printf("%s | %s | %g | %.2f\n", G, name.c_str(), wrong, t); fflush(stdout); }
template <class F> double check(F launch, const float* cy, const std::vector<float>& want) { CHECK(cudaMemset((void*)cy, 255, want.size() * 4)); launch(); LAUNCHED(); return largest_difference(to_host(cy, want.size()), want); }

int main(int c, char** v) {
  G = v[1]; std::string g = G;
  if (g == "every" || g == "size") {
    const size_t N = size_t(1) << 30; std::vector<float> x(N); for (size_t i = 0; i < N; i++) x[i] = (float)(i * 2654435761u >> 8); float *cx = to_card(x), *cy = on_card<float>(1 << 26);
    auto go = [&](int n, int jump) { std::vector<float> want(n); for (int i = 0; i < n; i++) want[i] = x[(size_t)i * jump]; auto f = [&] { every<<<(n + 255) / 256, 256>>>(cx, cy, n, jump); };
      double d = once ? 0 : check(f, cy, want); if (once && g == "size") { f(); f(); LAUNCHED(); } show(std::to_string(n) + " numbers, step " + std::to_string(jump), d, f); };
    if (g == "every") for (int j : {1, 2, 4, 8, 16}) go(1 << 26, j); else for (int k : {20, 21, 22, 23, 24, 25, 26}) for (int j : {1, 8}) go(1 << k, j);
  }
  if (g == "shapes") for (int k = 0; k < 4; k++) {      // the same number of weights in other shapes, and the GPT's wide layer
    const int S[4][2] = {{16384, 16000}, {65536, 4000}, {4000, 65536}, {1024, 256}}; int rows = S[k][0], cols = S[k][1]; auto x = std::vector<float>((size_t)rows * cols); for (size_t i = 0; i < x.size(); i++) x[i] = (int)(i % 7) - 3;
    std::vector<float> r(rows), q(cols); for (int i = 0; i < rows; i++) for (int j = 0; j < cols; j++) { r[i] += x[(size_t)i * cols + j]; q[j] += x[(size_t)i * cols + j]; }
    float *cx = to_card(x), *co = on_card<float>(65536); std::string s = std::to_string(rows) + " x " + std::to_string(cols);
    auto a = [&] { sum_columns<<<(cols + 255) / 256, 256>>>(cx, co, rows, cols); }; auto b = [&] { sum_rows<<<(rows + 255) / 256, 256>>>(cx, co, rows, cols); };
    show(s + ", columns", once ? 0 : check(a, co, q), a); show(s + ", rows", once ? 0 : check(b, co, r), b); cudaFree(cx); cudaFree(co);
  }
  if (g == "layout") {
    const int n = 1 << 26; auto p = numbers(3ul * n); std::vector<float> a(n), b(n), d(n), all(n), all3(n); std::vector<float4> f(n);
    for (int i = 0; i < n; i++) { a[i] = p[3ul * i]; b[i] = p[3ul * i + 1]; d[i] = p[3ul * i + 2]; f[i] = {a[i], b[i], d[i], 0}; all[i] = a[i] + b[i] + d[i]; }
    float *cp = to_card(p), *ca = to_card(a), *cb = to_card(b), *cd = to_card(d), *co = on_card<float>(n); float4* cf = to_card(f); int B = n / 256;
    auto k1 = [&] { packed_all<<<B, 256>>>(cp, co, n); }; auto k2 = [&] { arrays_all<<<B, 256>>>(ca, cb, cd, co, n); }; auto k3 = [&] { four_all<<<B, 256>>>(cf, co, n); };
    auto k4 = [&] { packed_one<<<B, 256>>>(cp, co, n); }; auto k5 = [&] { arrays_one<<<B, 256>>>(ca, co, n); }; auto k6 = [&] { four_one<<<B, 256>>>(cf, co, n); };
    show("packed, all three", check(k1, co, all), k1); show("three arrays, all three", check(k2, co, all), k2); show("fourth place empty, all three", check(k3, co, all), k3);
    show("packed, only x", check(k4, co, a), k4); show("three arrays, only x", check(k5, co, a), k5); show("fourth place empty, only x", check(k6, co, a), k6);
  }
  if (g == "lookup") {
    const size_t N = size_t(1) << 30; const int n = 1 << 26; std::vector<float> x(N); for (size_t i = 0; i < N; i++) x[i] = (float)(i * 2654435761u >> 8); float *cx = to_card(x), *cy = on_card<float>(n);
    for (int width : {1, 2, 4, 8, 16, 32, 64, 256, 4096}) for (int mixed : {0, 1}) { int m = n / width; size_t vocab = N / width; std::vector<int> token(m); std::mt19937 r(5); for (int i = 0; i < m; i++) token[i] = mixed ? r() % vocab : i;
      std::vector<float> want(n); for (int i = 0; i < n; i++) want[i] = x[(size_t)token[i / width] * width + i % width]; int* ct = to_card(token); auto f = [&] { look_up<<<n / 256, 256>>>(cx, ct, cy, n, width); };
      show(std::string(mixed ? "by chance" : "in order") + ", rows of " + std::to_string(width), once ? 0 : check(f, cy, want), f); cudaFree(ct); }
  }
  if (g == "stretched") {
    const int rows = 262144, cols = 1024, n = rows * cols; auto x = numbers(n), b = numbers(cols, 2); std::vector<float> full(n), want(n); for (int i = 0; i < n; i++) { full[i] = b[i % cols]; want[i] = x[i] + b[i % cols]; }
    float *cx = to_card(x), *cb = to_card(b), *cf = to_card(full), *cy = on_card<float>(n);
    auto s = [&] { add<<<n / 256, 256>>>(cx, cb, cy, rows, cols, 0, 1); }; auto f = [&] { add<<<n / 256, 256>>>(cx, cf, cy, rows, cols, cols, 1); };
    show("stretched, step of a row 0", check(s, cy, want), s); show("written out, step of a row 1024", check(f, cy, want), f);
  }
  if (g == "blocks") {
    const int cols = 1024, rows = 262144, n = rows * cols; auto x = numbers(n), b = numbers(cols, 2); std::vector<float> want(n); for (int i = 0; i < n; i++) want[i] = x[i] + b[i % cols];
    float *cx = to_card(x), *cb = to_card(b), *cy = on_card<float>(n);
    for (auto& s : {std::pair<int, int>{1, 256}, {4, 64}, {8, 32}, {16, 16}, {32, 8}, {64, 4}, {256, 1}}) { dim3 grid(cols / s.second, rows / s.first), block(s.second, s.first); auto f = [&] { if (grid.y > 65535) add_bias_row<<<n / 256, 256>>>(cx, cb, cy, n, cols); else add_bias<<<grid, block>>>(cx, cb, cy, rows, cols); };   // a grid has at most 65,535 rows of thread blocks
      show(std::to_string(s.first) + " rows x " + std::to_string(s.second) + " columns", check(f, cy, want), f); }
  }
}
