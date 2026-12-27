// Lesson 7: the same numbers added in two orders, by neighbouring threads (columns) and by threads a whole row apart (rows); then a jump that grows.
// Numbers of a matrix lie row by row: x[row][col] is number row * cols + col.
// counters: dram__bytes_op_read.sum,l1tex__average_t_sectors_per_request_pipe_lsu_mem_global_op_ld.ratio,sm__cycles_elapsed.max
#include "../kit.h"

// each thread adds one column: threads side by side read numbers side by side
__global__ void sum_columns(const float* x, float* out, int rows, int cols) {
  int col = blockIdx.x * blockDim.x + threadIdx.x; float s = 0;
  if (col < cols) { for (int row = 0; row < rows; row++) s += x[row * cols + col]; out[col] = s; }
}
// each thread adds one row: threads side by side read numbers that are a whole row apart
__global__ void sum_rows(const float* x, float* out, int rows, int cols) {
  int row = blockIdx.x * blockDim.x + threadIdx.x; float s = 0;
  if (row < rows) { for (int col = 0; col < cols; col++) s += x[row * cols + col]; out[row] = s; }
}
// the cure when the rows are wanted: one warp shares one row, each lane takes every 32nd number, then the 32 lanes add up
__global__ void sum_rows_together(const float* x, float* out, int rows, int cols) {
  int lane = threadIdx.x % 32, row = blockIdx.x * (blockDim.x / 32) + threadIdx.x / 32; float s = 0;
  if (row >= rows) return;
  for (int col = lane; col < cols; col += 32) s += x[row * cols + col];
  for (int d = 16; d > 0; d /= 2) s += __shfl_down_sync(0xffffffff, s, d);   // each lane adds the sum of the lane d places on
  if (lane == 0) out[row] = s;
}
// always n numbers are used, but only every jump-th place of a larger array
__global__ void every(const float* x, float* y, int n, int jump) { int i = blockIdx.x * blockDim.x + threadIdx.x; if (i < n) y[i] = x[(size_t)i * jump]; }

int main() {
  // the GPT's wide layer first: 1,024 x 256 weights; then a matrix that does not fit into the L2 cache
  for (int big : {0, 1}) {
    const int rows = big ? 16384 : 1024, cols = big ? 16000 : 256; const double bytes = 4.0 * rows * cols, calc = (double)rows * cols;
    auto x = numbers((size_t)rows * cols); std::vector<float> r(rows), c(cols);
    for (int i = 0; i < rows; i++) for (int j = 0; j < cols; j++) { r[i] += x[(size_t)i * cols + j]; c[j] += x[(size_t)i * cols + j]; }
    float *cx = to_card(x), *cr = on_card<float>(rows), *cc = on_card<float>(cols);
    auto a = [&] { sum_columns<<<(cols + 255) / 256, 256>>>(cx, cc, rows, cols); };
    auto b = [&] { sum_rows<<<(rows + 255) / 256, 256>>>(cx, cr, rows, cols); };
    auto d = [&] { sum_rows_together<<<rows / 8, 256>>>(cx, cr, rows, cols); };
    printf("%d rows x %d columns, %.0f bytes\n", rows, cols, bytes); snprintf(SIZE, 64, ", %d rows", rows);
    a(); LAUNCHED(); answer("sum of each column", largest_difference(to_host(cc, cols), c), "a loop");
    b(); LAUNCHED(); answer("sum of each row, one thread per row", largest_difference(to_host(cr, rows), r), "a loop");
    d(); LAUNCHED(); answer("sum of each row, one warp per row", largest_difference(to_host(cr, rows), r), "a loop");
    report("columns: neighbours read neighbours", card_ms(a), bytes, calc);
    report("rows: one thread per row", card_ms(b), bytes, calc);
    report("rows: one warp per row", card_ms(d), bytes, calc);
    cudaFree(cx); cudaFree(cr); cudaFree(cc);
  }
  SIZE[0] = 0; const int n = 1 << 26; float *x = on_card<float>((size_t)n * 16), *y = on_card<float>(n); CHECK(cudaMemset(x, 0, 64L * n));   // 4.3 billion bytes
  for (int jump : {1, 2, 4, 8, 16}) { char s[64]; snprintf(s, 64, "67,108,864 numbers, every %d%s", jump, jump == 1 ? "st" : jump == 2 ? "nd" : "th"); report(s, card_ms([&] { every<<<n / 256, 256>>>(x, y, n, jump); }), 8.0 * n, 0); }
}
