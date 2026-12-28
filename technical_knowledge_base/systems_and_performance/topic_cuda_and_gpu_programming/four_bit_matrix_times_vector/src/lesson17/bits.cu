// lesson 17, sections 6 and 8: one vector, weights of 32, 16, 8 and 4 bits; 4 bits with other group sizes; the GPT's wide layer; unpacking first; an empty kernel
#include "bench.h"
#include <cuda_fp16.h>
#define PLACE int lane = threadIdx.x % 32, row = blockIdx.x * (blockDim.x / 32) + threadIdx.x / 32; if (row >= rows) return; float sum = 0;
#define DONE sum = warp_sum(sum); if (lane == 0) y[row] = sum;
__global__ void times16(const __half* W, const float* x, float* y, int rows, int cols) {
  PLACE for (int c = lane; c < cols; c += 32) sum += __half2float(W[row * cols + c]) * x[c]; DONE
}
// 8 bits: four codes in a word, code - 128, a scale for each 32 weights
__global__ void times8(const unsigned* codes, const float* scale, const float4* x, float* y, int rows, int cols) {
  PLACE const int words = cols / 4;
  for (int w = lane; w < words; w += 32) {
    unsigned q = codes[row * words + w]; float4 a = x[w];
    float part = ((int)(q & 255) - 128) * a.x + ((int)(q >> 8 & 255) - 128) * a.y + ((int)(q >> 16 & 255) - 128) * a.z + ((int)(q >> 24) - 128) * a.w;
    sum += part * scale[(row * words + w) / 8];
  } DONE
}
// 4 bits, G weights share a scale
template <int G> __global__ void group(const unsigned* codes, const float* scale, const float4* x, float* y, int rows, int cols) {
  PLACE const int words = cols / 8;
  for (int w = lane; w < words; w += 32) {
    unsigned q = codes[row * words + w]; float4 a = x[w * 2], b = x[w * 2 + 1];
    float part = weight(q, 0) * a.x + weight(q, 1) * a.y + weight(q, 2) * a.z + weight(q, 3) * a.w + weight(q, 4) * b.x + weight(q, 5) * b.y + weight(q, 6) * b.z + weight(q, 7) * b.w;
    sum += part * scale[(row * words + w) / (G / 8)];
  } DONE
}
// unpack into floats in device memory, one thread for each word
__global__ void unpack(const unsigned* codes, const float* scale, float* W, int words) {
  int w = blockIdx.x * blockDim.x + threadIdx.x; if (w >= words) return; unsigned q = codes[w]; float s = scale[w / 4];
  ((float4*)W)[w * 2] = make_float4(weight(q, 0) * s, weight(q, 1) * s, weight(q, 2) * s, weight(q, 3) * s); ((float4*)W)[w * 2 + 1] = make_float4(weight(q, 4) * s, weight(q, 5) * s, weight(q, 6) * s, weight(q, 7) * s);
}
__global__ void nothing() {}
// two random halves in a word: without the top bit of the exponent each is smaller than 2, never infinite and never nan
__global__ void halves(unsigned* p, int n) { int i = blockIdx.x * blockDim.x + threadIdx.x; if (i < n) p[i] &= 0xbfffbfff; }
// 200 rows of y against a 64-bit loop. bits 32, 16: W holds floats or halves; 8, 4: codes c, and G weights share a scale of s
void right(const char* name, int bits, int G, const void* codes, const float* s, const float* x, const float* y, int R, int C) {
  std::vector<float> hx(C), hy(R), hs(C / std::min(G, C)), f(C); std::vector<unsigned> c(C / 4); std::vector<__half> h(C); CHECK(cudaMemcpy(hx.data(), x, C * 4, cudaMemcpyDeviceToHost)); CHECK(cudaMemcpy(hy.data(), y, R * 4, cudaMemcpyDeviceToHost)); int wrong = 0;
  for (int t = 0; t < 200; t++) { int r = (t * 1311LL + t) % R; size_t at = (size_t)r * C; double own = 0, size = 0;
    void* to = bits == 32 ? (void*)f.data() : bits == 16 ? (void*)h.data() : (void*)c.data(); CHECK(cudaMemcpy(to, (const char*)codes + at * bits / 8, C * bits / 8, cudaMemcpyDeviceToHost)); if (bits < 16) CHECK(cudaMemcpy(hs.data(), s + at / G, hs.size() * 4, cudaMemcpyDeviceToHost));
    for (int i = 0; i < C; i++) { double w = bits == 32 ? f[i] : bits == 16 ? __half2float(h[i]) : ((int)(c[i * bits / 32] >> bits * (i % (32 / bits)) & ((1 << bits) - 1)) - (1 << (bits - 1))) * (double)hs[i / G]; own += w * hx[i]; size += fabs(w * hx[i]); }
    wrong += !(fabs(hy[r] - own) <= 1e-6 * size); }
  printf("  check | %-31s | %d of 200 rows wrong\n", name, wrong);
}
int main() {
  const size_t N = 1ull << 30; float *W = on_card<float>(N), *x = on_card<float>(cols), *y = on_card<float>(rows), *s = on_card<float>(N / 32); unsigned* c = on_card<unsigned>(N / 4);
  fill_bits(c, N / 4, 1); fill_floats(x, cols, 2, 8); fill_floats(s, N / 32, 3, 1); fill_floats(W, N, 4, 1);
  auto line = [](const char* n, double bytes, float us) { double least = bytes / (bytes < 88e6 ? 7.0 : 1.70) / 1e6; printf("%-34s | MB %7.1f | least %8.2f | us %8.2f | share %.1f\n", n, bytes / 1e6, least, us, 100 * least / us); fflush(stdout); };
  for (int g = 0; g < 2; g++) {
    const int R = g ? 1024 : rows, C = g ? 256 : cols, B = (R + 7) / 8; const double n = (double)R * C; const char* t = g ? "GPT, " : ""; char q[80];
#define ROW(name, bytes, ...) snprintf(q, 80, "%s%s", t, name); CHECK(cudaMemset(y, 0xff, R * 4)); line(q, bytes, events([&] { __VA_ARGS__; }));
#define SEE(bits, G, codes, scales) if (!counting()) right(q, bits, G, codes, scales, x, y, R, C);
    ROW("32 bits", 4 * n, times32<<<B, 256>>>(W, x, y, R, C)) SEE(32, 1, W, s)
    ROW("4 bits, x one at a time", .625 * n, times4<<<B, 256>>>(c, s, x, y, R, C)) SEE(4, 32, c, s)
    ROW("4 bits", .625 * n, times4_wide<<<B, 256>>>(c, s, (float4*)x, y, R, C)) SEE(4, 32, c, s)
    ROW("8 bits", 1.125 * n, times8<<<B, 256>>>(c, s, (float4*)x, y, R, C)) SEE(8, 32, c, s)
    if (g) { ROW("nothing", 0, nothing<<<B, 256>>>()) continue; }
    ROW("4 bits, group 8", n, group<8><<<B, 256>>>(c, W, (float4*)x, y, R, C)) SEE(4, 8, c, W)
    ROW("4 bits, group 16", .75 * n, group<16><<<B, 256>>>(c, W, (float4*)x, y, R, C)) SEE(4, 16, c, W)
    ROW("4 bits, group 64", .5625 * n, group<64><<<B, 256>>>(c, s, (float4*)x, y, R, C)) SEE(4, 64, c, s)
    ROW("4 bits, group 128", .53125 * n, group<128><<<B, 256>>>(c, s, (float4*)x, y, R, C)) SEE(4, 128, c, s)
    ROW("4 bits, group 256", .515625 * n, group<256><<<B, 256>>>(c, s, (float4*)x, y, R, C)) SEE(4, 256, c, s)
    ROW("4 bits, group 4096", (.5 + 4. / 4096) * n, group<4096><<<B, 256>>>(c, s, (float4*)x, y, R, C)) SEE(4, 4096, c, s)
    ROW("unpack first", (.625 + 4 + 4) * n, unpack<<<(1 << 27) / 256, 256>>>(c, s, W, 1 << 27); times32<<<B, 256>>>(W, x, y, R, C)) SEE(4, 32, c, s)
  }
  // 16 bits last: random halves smaller than 2 over W
  fill_bits(W, N / 2, 5); halves<<<(1 << 29) / 256, 256>>>((unsigned*)W, 1 << 29); CHECK(cudaGetLastError());
  for (int g = 0; g < 2; g++) { const int R = g ? 1024 : rows, C = g ? 256 : cols; char q[80]; snprintf(q, 80, "%s16 bits", g ? "GPT, " : ""); line(q, 2. * R * C, events([&] { times16<<<(R + 7) / 8, 256>>>((__half*)W, x, y, R, C); })); if (!counting()) right(q, 16, 1, W, s, x, y, R, C); }
}
