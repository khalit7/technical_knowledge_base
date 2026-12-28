// lesson 17: shared by the measuring programs. The kernels are those of four_bits.cu (its main is renamed away)
#pragma once
#define main page_main
#include "four_bits.cu"
#undef main
#include <algorithm>
#include <chrono>
#include <functional>
#include <vector>
using Launch = std::function<void()>;
inline bool counting() { return getenv("KIT_ONCE"); }          // for the profiler: one launch each
// events: 100 launches (at least; at most half a second) to warm up, the middle of 21
inline float events(const Launch& go) {
  if (counting()) { go(); CHECK(cudaGetLastError()); CHECK(cudaDeviceSynchronize()); return 0; }
  auto t0 = std::chrono::steady_clock::now(); for (int k = 0; k < 100 && std::chrono::steady_clock::now() - t0 < std::chrono::milliseconds(500); k++) { go(); CHECK(cudaDeviceSynchronize()); }
  CHECK(cudaGetLastError()); cudaEvent_t a, b; CHECK(cudaEventCreate(&a)); CHECK(cudaEventCreate(&b)); std::vector<float> t;
  for (int k = 0; k < 21; k++) { float ms; CHECK(cudaEventRecord(a)); go(); CHECK(cudaEventRecord(b)); CHECK(cudaEventSynchronize(b)); CHECK(cudaEventElapsedTime(&ms, a, b)); t.push_back(ms * 1000); }
  CHECK(cudaGetLastError()); cudaEventDestroy(a); cudaEventDestroy(b); std::sort(t.begin(), t.end()); return t[10];
}
template <class T> T* on_card(size_t n) { T* p; CHECK(cudaMalloc(&p, n * sizeof(T))); return p; }
// random bits, and random floats of about -size to size, made on the card
__global__ void random_bits(unsigned* p, long long n, unsigned seed) { long long i = blockIdx.x * (long long)blockDim.x + threadIdx.x; if (i >= n) return; unsigned h = (unsigned)i * 2654435761u + seed; h ^= h >> 16; h *= 0x85ebca6bu; h ^= h >> 13; h *= 0xc2b2ae35u; h ^= h >> 16; p[i] = h; }
__global__ void random_floats(float* p, long long n, unsigned seed, float size) { long long i = blockIdx.x * (long long)blockDim.x + threadIdx.x; if (i >= n) return; unsigned h = (unsigned)i * 2654435761u + seed; h ^= h >> 16; h *= 0x85ebca6bu; h ^= h >> 13; h *= 0xc2b2ae35u; h ^= h >> 16; p[i] = ((int)(h >> 8) - 8388608) / 8388608.0f * size; }
inline void fill_bits(void* p, long long words, unsigned seed) { random_bits<<<(words + 1023) / 1024, 1024>>>((unsigned*)p, words, seed); CHECK(cudaGetLastError()); }
inline void fill_floats(float* p, long long n, unsigned seed, float size) { random_floats<<<(n + 1023) / 1024, 1024>>>(p, n, seed, size); CHECK(cudaGetLastError()); }
