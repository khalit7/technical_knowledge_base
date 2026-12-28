// Section 7 and the peak of section 1: the instruction in six number types, only products and no memory; sums in 16 and in 32 bits; does TF32 cut or round?
#include "bench.h"
#include <cuda_fp16.h>
#define MMA(NAME, KIND, TC, C4, CL) __device__ void NAME(TC* c, const unsigned* a, const unsigned* b) { asm volatile("mma.sync.aligned." KIND " " CL ", {%4,%5,%6,%7}, {%8,%9}, " CL ";" : C4(c[0]), C4(c[1]), C4(c[2]), C4(c[3]) : "r"(a[0]), "r"(a[1]), "r"(a[2]), "r"(a[3]), "r"(b[0]), "r"(b[1])); }
#define FOUR "{%0,%1,%2,%3}"
MMA(m_bf16, "m16n8k16.row.col.f32.bf16.bf16.f32", float, "+f", FOUR)
MMA(m_f16, "m16n8k16.row.col.f32.f16.f16.f32", float, "+f", FOUR)
MMA(m_f16_16, "m16n8k16.row.col.f16.f16.f16.f16", unsigned, "+r", "{%0,%1}")
MMA(m_tf32, "m16n8k8.row.col.f32.tf32.tf32.f32", float, "+f", FOUR)
MMA(m_fp8, "m16n8k32.row.col.f32.e4m3.e4m3.f32", float, "+f", FOUR)
MMA(m_s8, "m16n8k32.row.col.s32.s8.s8.s32", unsigned, "+r", FOUR)
template <int K> __device__ void any(float* c, const unsigned* a, const unsigned* b) {
  if (K == 0) m_bf16(c, a, b); if (K == 1) m_f16(c, a, b); if (K == 2) m_f16_16((unsigned*)c, a, b); if (K == 3) m_tf32(c, a, b); if (K == 4) m_fp8(c, a, b); if (K == 5) m_s8((unsigned*)c, a, b);
}
template <int K> __global__ void only_products(float* never, unsigned a, unsigned b, int turns) {      // 8 products after each other in every turn, no memory
  float c[8][4] = {}; unsigned x[4] = {a, a, a, a}, y[2] = {b, b};
  for (int r = 0; r < turns; r++)
    #pragma unroll
    for (int i = 0; i < 8; i++) any<K>(c[i], x, y);
  float s = 0; for (int i = 0; i < 8; i++) for (int j = 0; j < 4; j++) s += c[i][j]; if (s == 12345.678f) *never = s;
}
// (16 x inner) @ (inner x 8), one instruction for every 16 of inner, in float16; the sum is kept in 32 or in 16 bits
template <int K> __global__ void long_product(const half* A, const half* B, float* C, int inner) {
  int lane = threadIdx.x, g = lane / 4, p = lane % 4 * 2; float c[4] = {};
  auto pair = [](half lo, half hi) { __align__(4) half two[2] = {lo, hi}; return *(unsigned*)two; };
  for (int k = 0; k < inner; k += 16) {
    unsigned a[4], b[2]; for (int i = 0; i < 4; i++) { const half* q = A + (g + i % 2 * 8) * inner + k + p + i / 2 * 8; a[i] = pair(q[0], q[1]); } for (int i = 0; i < 2; i++) { const half* q = B + (k + p + i * 8) * 8 + g; b[i] = pair(q[0], q[8]); }
    any<K>(c, a, b);
  }
  for (int i = 0; i < 4; i++) C[(g + i / 2 * 8) * 8 + p + i % 2] = K == 2 ? __half2float(((half*)c)[i]) : c[i];
}
__global__ void tf32_of(const float* v, float* out, int n) {         // the warp multiplies 16 x 8 times the same number with 1: the sum of 8 is 8 x what the unit saw
  for (int i = blockIdx.x; i < n; i += gridDim.x) { unsigned x = *(unsigned*)&v[i], one = 0x3f800000, a[4] = {x, x, x, x}, b[2] = {one, one}; float c[4] = {}; m_tf32(c, a, b); if (threadIdx.x == 0) out[i] = c[0] / 8; }
}
int main(int argc, char** argv) {
  float* never = room<float>(1); const int turns = 4096, blocks = 170 * 32; const double many = 170.0 * 32 * 8 * turns * 8;
  auto peak = [&](const char* name, double products, Launch f) { double us = middle(f); printf("peak | %s | %.0f multiplications in one instruction | %.0f us | %.1f million million calculations per second\n", name, products, us, once() ? 0 : many * products * 2 / us / 1e6); fflush(stdout); };
  const unsigned bone = 0x3f803f80, hone = 0x3c003c00, fone = 0x3f800000, eone = 0x38383838, sone = 0x01010101;
  peak("bfloat16, sums 32 bits", 2048, [&] { only_products<0><<<blocks, 256>>>(never, bone, bone, turns); });
  peak("float16, sums 32 bits", 2048, [&] { only_products<1><<<blocks, 256>>>(never, hone, hone, turns); });
  peak("float16, sums 16 bits", 2048, [&] { only_products<2><<<blocks, 256>>>(never, hone, hone, turns); });
  peak("TF32, sums 32 bits", 1024, [&] { only_products<3><<<blocks, 256>>>(never, fone, fone, turns); });
  peak("FP8, sums 32 bits", 4096, [&] { only_products<4><<<blocks, 256>>>(never, eone, eone, turns); });
  peak("int8, sums 32 bits", 4096, [&] { only_products<5><<<blocks, 256>>>(never, sone, sone, turns); });
  if (once()) return 0;
  auto sums = [&](const char* name, int inner, float from, float to) {
    std::mt19937 rnd(7); std::vector<half> A(16 * inner), B(8 * inner); for (half& x : A) x = __float2half(from + (to - from) * (rnd() / 4294967296.0f)); for (half& x : B) x = __float2half(from + (to - from) * (rnd() / 4294967296.0f));
    std::vector<double> w(128); std::vector<float> loop(128); for (int r = 0; r < 16; r++) for (int c = 0; c < 8; c++) for (int k = 0; k < inner; k++) { double q = (double)__half2float(A[r * inner + k]) * __half2float(B[k * 8 + c]); w[r * 8 + c] += q; loop[r * 8 + c] += (float)q; }
    half *a = room<half>(16 * inner), *b = room<half>(8 * inner); float* c = room<float>(128); CHECK(cudaMemcpy(a, A.data(), 32 * inner, cudaMemcpyHostToDevice)); CHECK(cudaMemcpy(b, B.data(), 16 * inner, cudaMemcpyHostToDevice));
    for (int k = 1; k < 4; k++) { if (k == 1) long_product<1><<<1, 32>>>(a, b, c, inner); if (k == 2) long_product<2><<<1, 32>>>(a, b, c, inner); CHECK(cudaGetLastError()); std::vector<float> o = k == 3 ? loop : back(c, 128); std::vector<double> e; double size = 0, mean = 0; int small = 0; for (int i = 0; i < 128; i++) { e.push_back(fabs(o[i] - w[i])); size += fabs(w[i]) / 128; mean += (o[i] - w[i]) / 128; small += o[i] < w[i]; } std::sort(e.begin(), e.end());
      printf("sums | %s, inner %d | %s | first result %.4f, right %.4f | usual error %.2g largest %.2g mean %.2g | too small %d of 128 | results about %.4g\n", name, inner, k == 1 ? "32 bits" : k == 2 ? "16 bits" : "a float32 loop on the processor", o[0], w[0], e[64], e[127], mean, small, size); } };
  sums("numbers from -1 to 1", 4096, -1, 1); sums("numbers from 0 to 1", 4096, 0, 1); sums("only ones", 49152, 1, 1);
  const int n = 1 << 20; std::mt19937 rnd(3); std::vector<float> v(n); v[0] = 1.0009f; v[1] = 1.0019f; v[2] = -1.0019f; for (int i = 3; i < n; i++) v[i] = (rnd() % 2 ? 1 : -1) * (1 + rnd() / 4294967296.0f) * (float)(1 << rnd() % 8);
  float *V = room<float>(n), *O = room<float>(n); CHECK(cudaMemcpy(V, v.data(), n * 4, cudaMemcpyHostToDevice)); tf32_of<<<1024, 32>>>(V, O, n); CHECK(cudaGetLastError()); std::vector<float> o = back(O, n); int cut = 0, near = 0; double shift = 0;
  for (int i = 0; i < n; i++) { unsigned x = *(unsigned*)&v[i], c = x & 0xffffe000u, r = (x + 0x1000u) & 0xffffe000u; cut += o[i] == *(float*)&c; near += o[i] == *(float*)&r; shift += fabs(o[i]) / fabs(v[i]) - 1; }
  printf("tf32 | %.7g becomes %.7g | %.7g becomes %.7g | %.7g becomes %.7g | of %d numbers %d were cut, %d are the nearest | mean change of size %.2e\n", v[0], o[0], v[1], o[1], v[2], o[2], n, cut, near, shift / n);
}
