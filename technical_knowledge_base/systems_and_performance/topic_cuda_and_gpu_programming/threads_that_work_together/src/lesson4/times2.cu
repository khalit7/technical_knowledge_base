// Two controls: (1) a million atomic additions to one place, float against int; (2) the sum inside a thread block without the queue behind it: each thread block writes its sum to a place of its own.
#include "../../../src/world/kit.h"
__global__ void add_float(const float* loss, float* sum) { atomicAdd(&sum[0], loss[blockIdx.x * 256 + threadIdx.x]); }
__global__ void add_int(const int* count, int* sum) { atomicAdd(&sum[0], count[blockIdx.x * 256 + threadIdx.x]); }
#define PUT __shared__ float s[256]; int t = threadIdx.x; s[t] = loss[blockIdx.x * 256 + t]
__global__ void own_halving(const float* loss, float* out) { PUT; for (int half = 128; half > 0; half /= 2) { __syncthreads(); if (t < half) s[t] += s[t + half]; } if (t == 0) out[blockIdx.x] = s[0]; }
__global__ void own_one(const float* loss, float* out) { PUT; __syncthreads(); if (t == 0) { float a = 0; for (int k = 0; k < 256; k++) a += s[k]; out[blockIdx.x] = a; } }
__global__ void only_add(float* sum) { if (threadIdx.x == 0) atomicAdd(&sum[0], 1.0f); }
int main(int argc, char** argv) {
  if (argc > 1) { std::vector<float> v(1 << 20, 1); float *a = to_card(v), *b = on_card<float>(4096); if (argv[1][0] == 'h') own_halving<<<4096, 256>>>(a, b); else own_one<<<4096, 256>>>(a, b); LAUNCHED(); CHECK(cudaDeviceSynchronize()); return 0; }   // for the counters
  const int n = 1 << 20, big = 1 << 27; std::vector<float> l(big); std::vector<int> c(n); long long right = 0; for (int i = 0; i < big; i++) l[i] = i * 7LL % 23 * 0.25f; for (int i = 0; i < n; i++) right += c[i] = i * 7 % 23;
  float *x = to_card(l), *o = on_card<float>(big / 256); int *y = to_card(c), *p = on_card<int>(1);
  CHECK(cudaMemset(p, 0, 4)); add_int<<<n / 256, 256>>>(y, p); LAUNCHED(); printf("answer | int, one place | %d | right %lld\n", to_host(p, 1)[0], right);
  report("float, one place", card_ms([&] { add_float<<<n / 256, 256>>>(x, o); }), 4.0 * n, n); report("int, one place", card_ms([&] { add_int<<<n / 256, 256>>>(y, p); }), 4.0 * n, n);
  for (int m : {n, big}) { char w[80]; int B = m / 256;
#define T(name, bytes, ...) { snprintf(w, 80, "%d losses, %s", m, name); report(w, card_ms([&] { __VA_ARGS__; }), bytes, m); }
    auto good = [&](const char* k) { LAUNCHED(); auto r = to_host(o, B); int bad = 0; for (int b = 0; b < B; b++) { float q = 0; for (int t = 0; t < 256; t++) q += l[b * 256LL + t]; bad += q != r[b]; } printf("answer | %d losses, %s | wrong sums %d\n", m, k, bad); };
    own_halving<<<B, 256>>>(x, o); good("halving"); own_one<<<B, 256>>>(x, o); good("thread 0 adds");
    T("own place, halving", 4.0 * m, own_halving<<<B, 256>>>(x, o)) T("own place, thread 0 adds", 4.0 * m, own_one<<<B, 256>>>(x, o)) T("only the atomic additions", 4.0, only_add<<<B, 256>>>(o)) }
}
