// The counts of sections 3 to 7: how many results are wrong, with and without a barrier. The losses are those of mean_race.cu. usage: probe <which>
#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>
#define CHECK(call) if (cudaError_t e = (call)) { printf("%s: %s\n", #call, cudaGetErrorString(e)); exit(1); }
const int N = 1048576, B = N / 256;
static float loss[N], back[N];

// ---- section 3: shared memory is not cleared. This kernel writes one place only, number k, and shows the first four. (k comes from outside: if the compiler sees that nothing was written, it deletes the reads.)
__global__ void look(float* out, int k) {
  __shared__ float s[256];
  int t = threadIdx.x;
  if (t == 0) s[k] = -1;
  __syncthreads();
  if (t < 4) out[t] = s[t];
}
// one round: 256 losses become 128 sums of two
__global__ void add_pairs(const float* loss, float* pair) {
  __shared__ float s[256];
  int t = threadIdx.x, b = blockIdx.x;
  s[t] = loss[b * 256 + t];
  __syncthreads();
  if (t < 128) pair[b * 128 + t] = s[t] + s[t + 128];
}
// WRONG on purpose: the barrier is missing
__global__ void add_pairs_no_barrier(const float* loss, float* pair) {
  __shared__ float s[256];
  int t = threadIdx.x, b = blockIdx.x;
  s[t] = loss[b * 256 + t];
  if (t < 128) pair[b * 128 + t] = s[t] + s[t + 128];
}
// the same with the 32 threads of one warp, half = 16
__global__ void add_pairs_one_warp(const float* loss, float* pair) {
  __shared__ float s[32];
  int t = threadIdx.x, b = blockIdx.x;
  s[t] = loss[b * 32 + t];
  if (t < 16) pair[b * 16 + t] = s[t] + s[t + 16];
}
// ---- section 5: all rounds
__global__ void block_sums(const float* loss, float* out) {
  __shared__ float s[256];
  int t = threadIdx.x, b = blockIdx.x;
  s[t] = loss[b * 256 + t];
  for (int half = 128; half > 0; half /= 2) {
    __syncthreads();
    if (t < half) s[t] += s[t + half];
  }
  if (t == 0) out[b] = s[0];
}
// WRONG on purpose: a barrier before the first round only
__global__ void block_sums_one_barrier(const float* loss, float* out) {
  __shared__ float s[256];
  int t = threadIdx.x, b = blockIdx.x;
  s[t] = loss[b * 256 + t];
  __syncthreads();
  for (int half = 128; half > 0; half /= 2) {
    if (t < half) s[t] += s[t + half];
  }
  if (t == 0) out[b] = s[0];
}
// one warp, halving without any barrier
__global__ void block_sums_one_warp(const float* loss, float* out) {
  __shared__ float s[32];
  int t = threadIdx.x, b = blockIdx.x;
  s[t] = loss[b * 32 + t];
  for (int half = 16; half > 0; half /= 2) if (t < half) s[t] += s[t + half];
  if (t == 0) out[b] = s[0];
}
// ---- section 6: WRONG on purpose, each thread block adds its sum with +=
__global__ void blocks_race(const float* loss, float* sum, int n) {
  __shared__ float s[256];
  int t = threadIdx.x, i = blockIdx.x * blockDim.x + t;
  s[t] = i < n ? loss[i] : 0;
  for (int half = 128; half > 0; half /= 2) {
    __syncthreads();
    if (t < half) s[t] += s[t + half];
  }
  if (t == 0) sum[0] += s[0];
}
// ---- section 7: barriers that not everybody reaches. Forbidden: only the reading threads wait
__global__ void block_sums_inside(const float* loss, float* out) {
  __shared__ float s[256];
  int t = threadIdx.x, b = blockIdx.x;
  s[t] = loss[b * 256 + t];
  for (int half = 128; half > 0; half /= 2) {
    if (t < half) {
      __syncthreads();
      s[t] += s[t + half];
    }
  }
  if (t == 0) out[b] = s[0];
}
// forbidden: only the lower half waits, everybody reads
__global__ void other_half(const float* loss, float* out) {
  __shared__ float s[256];
  int t = threadIdx.x, i = blockIdx.x * 256 + t;
  s[t] = loss[i];
  if (t < 128) __syncthreads();
  out[i] = s[t] + s[(t + 128) % 256];
}

float *closs, *cout;
void get(int n) { CHECK(cudaGetLastError()); CHECK(cudaMemcpy(back, cout, n * sizeof(float), cudaMemcpyDeviceToHost)); }
void clear() { CHECK(cudaMemset(cout, 0, N * sizeof(float))); }
int pairs_wrong(int size) { get(N / 2); int w = 0, h = size / 2; for (int k = 0; k < N / 2; k++) { int b = k / h, t = k % h; w += back[k] != loss[b * size + t] + loss[b * size + t + h]; } return w; }
int sums_wrong(int size) { get(N / size); int w = 0; for (int b = 0; b < N / size; b++) { float q = 0; for (int t = 0; t < size; t++) q += loss[b * size + t]; w += back[b] != q; } return w; }

int main(int argc, char** argv) {
  int which = atoi(argv[1]);
  for (int i = 0; i < N; i++) loss[i] = i * 7 % 23 * 0.25f;
  CHECK(cudaMalloc(&closs, N * sizeof(float))); CHECK(cudaMalloc(&cout, N * sizeof(float)));
  CHECK(cudaMemcpy(closs, loss, N * sizeof(float), cudaMemcpyHostToDevice));
  if (which == 3) for (int r = 0; r < 3; r++) {
    add_pairs<<<B, 256>>>(closs, cout + 4); CHECK(cudaMemset(cout, 0, 16)); look<<<1, 256>>>(cout, 2); get(4);   // before it, an ordinary kernel that put the losses of its block there
    printf("%g %g %g %g\n", back[0], back[1], back[2], back[3]);
  }
  if (which == 4) for (int r = 0; r < 5; r++) {
    add_pairs_no_barrier<<<B, 256>>>(closs, cout); int a = pairs_wrong(256);
    if (r == 1) { int shown = 0; for (int k = 0; k < N / 2 && shown < 6; k++) { int b = k / 128, t = k % 128; float x = loss[b * 256 + t], y = loss[b * 256 + t + 128]; if (back[k] != x + y) { printf("first wrong: block %d thread %d: %g + %g, got %g\n", b, t, x, y, back[k]); shown++; k += 31; } } }
    clear(); add_pairs<<<B, 256>>>(closs, cout); int c = pairs_wrong(256);
    clear(); add_pairs_one_warp<<<N / 32, 32>>>(closs, cout); int o = pairs_wrong(32);
    printf("wrong pairs of %d: no barrier %d, with barrier %d, one warp without barrier %d\n", N / 2, a, c, o);
  }
  if (which == 5) for (int r = 0; r < 5; r++) {
    clear(); block_sums_one_barrier<<<B, 256>>>(closs, cout); int a = sums_wrong(256);
    clear(); block_sums<<<B, 256>>>(closs, cout); int c = sums_wrong(256);
    clear(); block_sums_one_warp<<<N / 32, 32>>>(closs, cout); int o = sums_wrong(32);
    printf("wrong sums of %d: one barrier %d, a barrier in every round %d; of %d with one warp and no barrier %d\n", B, a, c, N / 32, o);
  }
  if (which == 6) for (int n : {200, 256, 512, 2560, N}) {
    float right = 0; for (int i = 0; i < n; i++) right += loss[i];
    int ok = 0; printf("%7d losses, %4d thread blocks, right %.2f:", n, (n + 255) / 256, right);
    for (int r = 0; r < 10; r++) { clear(); blocks_race<<<(n + 255) / 256, 256>>>(closs, cout, n); get(1); ok += back[0] == right; printf(" %.2f", back[0]); }
    printf("   right: %d of 10\n", ok);
  }
  if (which == 7) for (int r = 0; r < 5; r++) {
    clear(); block_sums_inside<<<B, 256>>>(closs, cout); int a = sums_wrong(256);
    clear(); other_half<<<B, 256>>>(closs, cout); get(N); int w = 0; for (int i = 0; i < N; i++) w += back[i] != loss[i] + loss[i / 256 * 256 + (i + 128) % 256];
    printf("barrier inside if (t < half): wrong sums %d of %d; only the lower half waits: wrong %d of %d\n", a, B, w, N);
  }
}
