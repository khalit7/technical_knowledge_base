// Lesson 12's variants beside the page's kernels (sum.cu, softmax.cu, layernorm.cu are included by the bench programs with their main renamed).
#pragma once
#define PLACE int t = threadIdx.x, lane = t % 32, warp = t / 32
// one place for each thread block, no atomic: what the way inside the block costs
__global__ void own_halving(const float* loss, float* out) { PLACE; (void)lane; (void)warp; __shared__ float s[256]; s[t] = loss[blockIdx.x * 256 + t]; for (int half = 128; half > 0; half /= 2) { __syncthreads(); if (t < half) s[t] += s[t + half]; } if (t == 0) out[blockIdx.x] = s[0]; }
__global__ void own_one(const float* loss, float* out) { PLACE; (void)lane; (void)warp; __shared__ float s[256]; s[t] = loss[blockIdx.x * 256 + t]; __syncthreads(); if (t == 0) { float v = 0; for (int k = 0; k < 256; k++) v += s[k]; out[blockIdx.x] = v; } }
__global__ void own_shuffle(const float* loss, float* out) { PLACE; __shared__ float s[32]; float v = warp_sum(loss[blockIdx.x * 256 + t]); if (lane == 0) s[warp] = v; __syncthreads(); if (warp == 0) { v = warp_sum(lane < 8 ? s[lane] : 0); if (lane == 0) out[blockIdx.x] = v; } }
// lesson 4's kernel
__global__ void lesson4(const float* loss, float* sum, int n) { __shared__ float s[256]; int t = threadIdx.x, i = blockIdx.x * blockDim.x + t; s[t] = i < n ? loss[i] : 0; for (int half = 128; half > 0; half /= 2) { __syncthreads(); if (t < half) s[t] += s[t + half]; } if (t == 0) atomicAdd(&sum[0], s[0]); }
__global__ void nothing() {}
__global__ void only_add(float* sum) { if (threadIdx.x == 0) atomicAdd(&sum[0], 1.0f); }

// softmax of rows of 64: the way from the first kernel to the page's, one change at a time
#define ROW_THREAD int row = blockIdx.x * blockDim.x + threadIdx.x; if (row >= rows) return; long long f = (long long)row * 64
#define ROW_WARP int lane = threadIdx.x % 32, row = blockIdx.x * (blockDim.x / 32) + threadIdx.x / 32; if (row >= rows) return; long long i = (long long)row * 64 + lane
__global__ void sm_formula(const float* x, float* y, int rows) { ROW_THREAD; float s = 0; for (int c = 0; c < 64; c++) s += expf(x[f + c]); for (int c = 0; c < 64; c++) y[f + c] = expf(x[f + c]) / s; }
__global__ void sm_thread(const float* x, float* y, int rows) { ROW_THREAD; float m = -INFINITY, s = 0; for (int c = 0; c < 64; c++) m = fmaxf(m, x[f + c]); for (int c = 0; c < 64; c++) s += expf(x[f + c] - m); for (int c = 0; c < 64; c++) y[f + c] = expf(x[f + c] - m) / s; }
// a warp for each row, but each pass reads the row again from the card's memory (volatile: the compiler may not keep the numbers)
__global__ void sm_warp_again(const volatile float* x, float* y, int rows) { ROW_WARP; float a = x[i], b = x[i + 32]; float m = warp_max(fmaxf(a, b)); a = x[i]; b = x[i + 32]; float s = warp_sum(expf(a - m) + expf(b - m)); a = x[i]; b = x[i + 32]; y[i] = expf(a - m) / s; y[i + 32] = expf(b - m) / s; }
__global__ void sm_warp_once(const float* x, float* y, int rows) { ROW_WARP; float a = x[i], b = x[i + 32]; float m = warp_max(fmaxf(a, b)); a = expf(a - m); b = expf(b - m); float s = warp_sum(a + b); y[i] = a / s; y[i + 32] = b / s; }
// the puzzle's formula with a warp for each row; volatile: both loops read, as in the puzzle's kernel, so only the assignment differs
__global__ void wf_whole(const volatile float* x, float* y, int rows) { ROW_WARP; float a = x[i], b = x[i + 32], s = warp_sum(expf(a) + expf(b)); a = x[i]; b = x[i + 32]; y[i] = expf(a) / s; y[i + 32] = expf(b) / s; }
// where the time goes: both reading loops with one write per row; only the 64 writes per row. First one thread for each row, then one warp
__global__ void tr_reads(const float* x, float* y, int rows) { ROW_THREAD; float s = 0, q = 0; for (int c = 0; c < 64; c++) s += expf(x[f + c]); for (int c = 0; c < 64; c++) q += expf(x[f + c]) / s * c; y[row] = q; }
__global__ void tr_writes(float* y, int rows) { ROW_THREAD; for (int c = 0; c < 64; c++) y[f + c] = row + c; }
__global__ void wr_reads(const volatile float* x, float* y, int rows) { ROW_WARP; float a = x[i], b = x[i + 32], s = warp_sum(expf(a) + expf(b)); a = x[i]; b = x[i + 32]; float q = warp_sum((expf(a) * lane + expf(b) * (lane + 32)) / s); if (lane == 0) y[row] = q; }
__global__ void wr_writes(float* y, int rows) { ROW_WARP; y[i] = row + lane; y[i + 32] = row + lane + 32; }
// one thread for each row, but only gridDim.x * blockDim.x rows open at a time
__global__ void few_open(const float* x, float* y, int rows) { int all = gridDim.x * blockDim.x; for (int row = blockIdx.x * blockDim.x + threadIdx.x; row < rows; row += all) { long long f = (long long)row * 64; float s = 0; for (int c = 0; c < 64; c++) s += expf(x[f + c]); for (int c = 0; c < 64; c++) y[f + c] = expf(x[f + c]) / s; } }
__global__ void plain_copy(const float* x, float* y) { long long i = blockIdx.x * 256ll + threadIdx.x; y[i] = x[i]; }
// LayerNorm of rows of 256 with scale and shift
__global__ void ln_thread(const float* x, const float* scale, const float* shift, float* y, int rows) { int row = blockIdx.x * blockDim.x + threadIdx.x; if (row >= rows) return; long long f = (long long)row * 256; float mean = 0, var = 0;
  for (int c = 0; c < 256; c++) mean += x[f + c]; mean /= 256; for (int c = 0; c < 256; c++) { float d = x[f + c] - mean; var += d * d; } float root = sqrtf(var / 256 + 1e-5f); for (int c = 0; c < 256; c++) y[f + c] = (x[f + c] - mean) / root * scale[c] + shift[c]; }
