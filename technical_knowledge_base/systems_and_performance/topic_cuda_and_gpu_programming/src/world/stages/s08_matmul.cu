// Lesson 8: A (rows x inner) times B (inner x cols), plain, in tiles, and in tiles with 4 x 4 results per thread. Numbers lie row by row.
// counters: dram__bytes_op_read.sum,l1tex__m_xbar2l1tex_read_bytes.sum,smsp__inst_executed_op_global_ld.sum,smsp__inst_executed_op_shared_ld.sum,smsp__inst_executed.sum
#include "../kit.h"
#include "matmul_patch.h"

// plain: one thread per number of the result; it fetches its row of A and its column of B from device memory
__global__ void matmul_plain(const float* A, const float* B, float* C, int rows, int inner, int cols) {
  int row = blockIdx.y * blockDim.y + threadIdx.y, col = blockIdx.x * blockDim.x + threadIdx.x;
  if (row >= rows || col >= cols) return;
  float s = 0;
  for (int k = 0; k < inner; k++) s += A[row * inner + k] * B[k * cols + col];
  C[row * cols + col] = s;
}
// tiled: a thread block fetches one tile of A and one of B into shared memory, where every number is used T times. All sizes must be multiples of T.
constexpr int T = 16;                                    // the side of a tile, fixed when the kernel is built
__global__ void matmul_tiled(const float* A, const float* B, float* C, int rows, int inner, int cols) {
  __shared__ float a[T][T], b[T][T];
  int r = threadIdx.y, c = threadIdx.x, row = blockIdx.y * T + r, col = blockIdx.x * T + c;
  float s = 0;
  for (int tile = 0; tile < inner; tile += T) {
    a[r][c] = A[row * inner + tile + c];                 // one number of each: together the block fetches both tiles
    b[r][c] = B[(tile + r) * cols + col];
    __syncthreads();                                     // wait until both tiles are complete
    for (int k = 0; k < T; k++) s += a[r][k] * b[k][c];
    __syncthreads();                                     // wait until nobody needs the old tiles
  }
  C[row * cols + col] = s;
}

int main() {
  struct { int rows, inner, cols; const char* name; } sizes[] = {{512, 256, 1024, "GPT, wide layer"}, {4096, 4096, 4096, "4096 x 4096 x 4096"}};
  for (auto z : sizes) {
    int R = z.rows, K = z.inner, C = z.cols; double calc = 2.0 * R * K * C, bytes = 4.0 * ((double)R * K + (double)K * C + (double)R * C); char s[80];
    float *A = to_card(numbers((size_t)R * K, 1)), *B = to_card(numbers((size_t)K * C, 2)), *c = on_card<float>((size_t)R * C);
    auto plain = [&] { matmul_plain<<<dim3(C / 16, R / 16), dim3(16, 16)>>>(A, B, c, R, K, C); };
    auto t16 = [&] { matmul_tiled<<<dim3(C / 16, R / 16), dim3(16, 16)>>>(A, B, c, R, K, C); };
    auto p4 = [&] { matmul_patch<4, 64, 32><<<dim3(C / 64, R / 64), 256>>>(A, B, c, R, K, C); };
    printf("%s: %.0f multiplications, %.0f bytes in the three matrices\n", z.name, calc / 2, bytes);
    if (R == 512) {                                       // the answer, against a loop on the processor in 64 bit
      auto a = to_host(A, R * K), b = to_host(B, K * C); std::vector<double> w(R * C);
      for (int i = 0; i < R; i++) for (int k = 0; k < K; k++) for (int j = 0; j < C; j++) w[i * C + j] += (double)a[i * K + k] * b[k * C + j];
      plain(); LAUNCHED(); answer("plain", largest_difference(to_host(c, R * C), w), "a loop in 64 bit");
      t16(); LAUNCHED(); answer("tiles of 16", largest_difference(to_host(c, R * C), w), "a loop in 64 bit");
      p4(); LAUNCHED(); answer("tiles of 64, 4 x 4 results per thread", largest_difference(to_host(c, R * C), w), "a loop in 64 bit");
    }
    snprintf(s, 80, "%s, plain", z.name); report(s, card_ms(plain), bytes, calc);
    snprintf(s, 80, "%s, tiles of 16", z.name); report(s, card_ms(t16), bytes, calc);
    snprintf(s, 80, "%s, 4 x 4 per thread", z.name); report(s, card_ms(p4), bytes, calc);
    cudaFree(A); cudaFree(B); cudaFree(c);
  }
}
