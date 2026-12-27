// Lesson 17: a matrix times ONE vector, as when a model writes one token: every weight is used once, so the bytes of the weights are the limit. In 32 bits, and in 4 bits.
// 4 bits: 32 weights of a row share one scale (a float). weight = (code - 8) * scale, code 0 to 15; two codes in one byte, the first one in the lower half.
// counters: dram__bytes_op_read.sum,dram__bytes_op_write.sum
#include "../kit.h"
#include "rows.h"

// 32 bits, one warp per row
__global__ void times_vector(const float* W, const float* x, float* y, int rows, int cols) {
  const int lane = threadIdx.x % 32, row = blockIdx.x * (blockDim.x / 32) + threadIdx.x / 32; if (row >= rows) return;
  W += (size_t)row * cols; float s = 0;
  for (int c = lane; c < cols; c += 32) s += W[c] * x[c];
  s = warp_sum(s); if (lane == 0) y[row] = s;
}
// 4 bits, slow: every lane fetches its byte, takes one code out of it, and fetches the scale for that one weight
__global__ void four_slow(const unsigned char* codes, const float* scale, const float* x, float* y, int rows, int cols) {
  const int lane = threadIdx.x % 32, row = blockIdx.x * (blockDim.x / 32) + threadIdx.x / 32; if (row >= rows) return;
  codes += (size_t)row * cols / 2; scale += (size_t)row * cols / 32; float s = 0;
  for (int c = lane; c < cols; c += 32) { const int code = c % 2 ? codes[c / 2] >> 4 : codes[c / 2] & 15; s += (code - 8) * scale[c / 32] * x[c]; }
  s = warp_sum(s); if (lane == 0) y[row] = s;
}
// 4 bits, fast: every lane fetches 16 bytes at once, a whole group of 32 weights, and multiplies by the scale once at the end
__global__ void four_fast(const uint4* codes, const float* scale, const float4* x, float* y, int rows, int cols) {
  const int lane = threadIdx.x % 32, row = blockIdx.x * (blockDim.x / 32) + threadIdx.x / 32; if (row >= rows) return;
  codes += (size_t)row * cols / 32; scale += (size_t)row * cols / 32; float s = 0;
  for (int g = lane; g < cols / 32; g += 32) {
    const uint4 v = codes[g]; const unsigned word[4] = {v.x, v.y, v.z, v.w}; float part = 0;
    #pragma unroll
    for (int k = 0; k < 8; k++) {
      const float4 a = x[g * 8 + k]; const unsigned q = word[k / 2] >> (k % 2 * 16);
      part += ((int)(q & 15) - 8) * a.x + ((int)(q >> 4 & 15) - 8) * a.y + ((int)(q >> 8 & 15) - 8) * a.z + ((int)(q >> 12 & 15) - 8) * a.w;
    }
    s += part * scale[g];
  }
  s = warp_sum(s); if (lane == 0) y[row] = s;
}

int main() {
  struct { int rows, cols; const char* what; } sizes[] = {{1024, 256, "GPT, wide layer"}, {32768, 32768, "32,768 x 32,768"}};
  for (auto z : sizes) {
    const int R = z.rows, C = z.cols; const size_t n = (size_t)R * C; char s[80];
    auto w = numbers(n, 1), x = numbers(C, 2); std::vector<unsigned char> codes(n / 2); std::vector<float> scale(n / 32), back(R <= 1024 ? n : 0); double off = 0;
    for (size_t g = 0; g < n / 32; g++) {                                     // the scale: the largest weight of the group becomes 7 steps
      float m = 0; for (int i = 0; i < 32; i++) m = std::max(m, std::fabs(w[g * 32 + i])); scale[g] = m / 7;
      for (int i = 0; i < 32; i++) { int q = (int)std::lround(w[g * 32 + i] / scale[g]) + 8; codes[g * 16 + i / 2] |= q << (i % 2 * 4); off = std::max(off, (double)std::fabs((q - 8) * scale[g] - w[g * 32 + i])); if (back.size()) back[g * 32 + i] = (q - 8) * scale[g]; }
    }
    float *cw = to_card(w), *cx = to_card(x), *cs = to_card(scale), *y = on_card<float>(R); unsigned char* cc = to_card(codes);
    printf("%s: %.0f bytes in 32 bits, %.0f in 4 bits with scales, a weight moves by at most %.3g\n", z.what, 4.0 * n, n / 2.0 + n / 8.0, off);
    auto full = [&] { times_vector<<<R / 8, 256>>>(cw, cx, y, R, C); }; auto slow = [&] { four_slow<<<R / 8, 256>>>(cc, cs, cx, y, R, C); }; auto fast = [&] { four_fast<<<R / 8, 256>>>((uint4*)cc, cs, (float4*)cx, y, R, C); };
    full(); LAUNCHED(); auto exact = to_host(y, R); slow(); LAUNCHED(); auto a = to_host(y, R); fast(); LAUNCHED(); auto b = to_host(y, R);
    if (back.size()) { std::vector<double> r(R), q(R); for (size_t i = 0; i < n; i++) { r[i / C] += (double)w[i] * x[i % C]; q[i / C] += (double)back[i] * x[i % C]; }
      answer("32 bits", largest_difference(exact, r), "a loop in 64 bit"); answer("4 bits, slow", largest_difference(a, q), "a loop over the 4-bit weights"); answer("4 bits, fast", largest_difference(b, q), "a loop over the 4-bit weights"); }
    else answer("4 bits, fast", largest_difference(b, a), "the slow kernel");
    double top = 0; for (float v : exact) top = std::max(top, (double)std::fabs(v)); printf("price of 4 bits: a result moves by at most %.3g, the largest result is %.3g\n", largest_difference(b, exact), top);
    snprintf(s, 80, "%s, 32 bits", z.what); report(s, card_ms(full), 4.0 * n, 2.0 * n);
    snprintf(s, 80, "%s, 4 bits, one code at a time", z.what); report(s, card_ms(slow), n * .625, 2.0 * n);
    snprintf(s, 80, "%s, 4 bits, 32 codes at a time", z.what); report(s, card_ms(fast), n * .625, 2.0 * n);
    cudaFree(cw); cudaFree(cx); cudaFree(cs); cudaFree(y); cudaFree(cc);
  }
}
