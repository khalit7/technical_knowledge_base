// lesson 17, Advanced A3: (1) the same kernel measured again and again in one program, with x in several places; (2) 16 vectors with 1 to 16 warps on each SM: 170 thread blocks that stay and take their rows in a loop. Answers of (1) against a 64-bit loop, of (2) against (1)'s kernel
#include "bench.h"
#undef main
#define main vectors_main
#include "vectors.cu"
#undef main
template <int V, int R> __global__ void stay(const unsigned* codes, const float* scale, const float4* x, float* y, int rows, int cols) {
  int lane = threadIdx.x % 32, warps = blockDim.x / 32; const int words = cols / 8;
  for (int first = (blockIdx.x * warps + threadIdx.x / 32) * R; first < rows; first += gridDim.x * warps * R) {
    float sum[R][V]; EACH(r, R) EACH(v, V) sum[r][v] = 0;
    for (int i = lane; i < words; i += 32) {
      float w[R][8]; EACH(r, R) { int place = (first + r) * words + i; unsigned word = codes[place]; float s = scale[place / 4]; EACH(k, 8) w[r][k] = weight(word, k) * s; }
      EACH(v, V) { float4 a = x[v * (cols / 4) + i * 2], b = x[v * (cols / 4) + i * 2 + 1]; EACH(r, R) sum[r][v] += w[r][0] * a.x + w[r][1] * a.y + w[r][2] * a.z + w[r][3] * a.w + w[r][4] * b.x + w[r][5] * b.y + w[r][6] * b.z + w[r][7] * b.w; }
    }
    EACH(r, R) EACH(v, V) { float t = warp_sum(sum[r][v]); if (lane == 0) y[(first + r) * V + v] = t; }
  }
}
template <int V, int R> void warps(std::initializer_list<int> counts) {
  std::vector<float> a((size_t)rows * V), b(a.size()); four<V, R><<<rows / R / 8, 256>>>(gc, gs, (float4*)gx, gy, rows, cols); CHECK(cudaGetLastError()); CHECK(cudaMemcpy(a.data(), gy, a.size() * 4, cudaMemcpyDeviceToHost));
  for (int n : counts) {
    CHECK(cudaMemset(gy, 0xff, a.size() * 4)); stay<V, R><<<170, n * 32>>>(gc, gs, (float4*)gx, gy, rows, cols); CHECK(cudaGetLastError()); CHECK(cudaMemcpy(b.data(), gy, a.size() * 4, cudaMemcpyDeviceToHost)); int wrong = 0; for (size_t i = 0; i < a.size(); i++) wrong += !(fabsf(a[i] - b[i]) <= 1e-3f);
    printf("%d vectors, %d rows | %2d warps on an SM | %.0f us | unlike %d\n", V, R, n, events([&] { stay<V, R><<<170, n * 32>>>(gc, gs, (float4*)gx, gy, rows, cols); }), wrong); fflush(stdout);
  }
}
int main() {
  const size_t N = 1ull << 30; gW = on_card<float>(N); gx = on_card<float>(cols * MOST); gy = on_card<float>((size_t)rows * MOST); gs = on_card<float>(N / 32); gc = on_card<unsigned>(N / 8);
  fill_bits(gc, N / 8, 1); fill_floats(gx, cols * MOST, 2, 8); fill_floats(gs, N / 32, 3, .01f); fill_floats(gW, N, 4, 1); reference();
  float *base = on_card<float>(cols * MOST + (1 << 22)), *old = gx;
  for (int off : {1 << 22, 65536, 0, 1024, 0, 1 << 22, 0}) { gx = base + off; CHECK(cudaMemcpy(gx, old, cols * 32 * 4, cudaMemcpyDeviceToDevice)); printf("x at %d\n", off); rowsof<8, 4>(); rowsof<16, 8>(); }
  gx = old; warps<16, 8>({4, 6, 8}); warps<16, 4>({4, 8, 12});
}
