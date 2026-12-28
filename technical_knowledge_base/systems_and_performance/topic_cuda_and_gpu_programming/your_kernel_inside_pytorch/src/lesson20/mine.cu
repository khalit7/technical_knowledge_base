// four operators of our own: square, softmax, its way back, attention
#include <c10/cuda/CUDAGuard.h>
#include <c10/cuda/CUDAStream.h>
#include <torch/extension.h>

using c10::cuda::CUDAGuard;
using c10::cuda::getCurrentCUDAStream;

// after a launch: was it refused?
void check_launch(const char* name) {
  cudaError_t e = cudaGetLastError();
  TORCH_CHECK(e == cudaSuccess, name, ": ", cudaGetErrorString(e));
}

// ---------------------------------------------------------------- square

template <typename T>
__global__ void square(const T* x, T* y, long long n) {
  long long i = (long long)blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) y[i] = x[i] * x[i];
}

template <typename T>
void launch_square(const at::Tensor& x, at::Tensor& y) {
  long long n = x.numel();
  square<T><<<(n + 255) / 256, 256, 0, getCurrentCUDAStream()>>>(
      x.const_data_ptr<T>(), y.mutable_data_ptr<T>(), n);
}

at::Tensor square_card(const at::Tensor& given) {
  at::Tensor x = given.contiguous();     // one after the other, no gaps
  at::Tensor y = at::empty_like(x);      // from PyTorch's memory pool
  if (x.numel() == 0) return y;          // a launch of nothing is an error
  CUDAGuard on(x.device());              // launch on the card where x lies
  if (x.scalar_type() == at::kFloat) launch_square<float>(x, y);
  else if (x.scalar_type() == at::kDouble) launch_square<double>(x, y);
  else TORCH_CHECK(false, "mine::square takes float32 and float64, not ",
                   x.scalar_type());
  check_launch("mine::square");
  return y;
}

// --------------------------------------- scale, mask and softmax in one

// the sum over the 32 lanes of a warp; every lane gets it
__device__ float warp_sum(float v) {
  for (int d = 16; d > 0; d /= 2)
    v += __shfl_xor_sync(0xffffffff, v, d);
  return v;
}

// the same with the largest number
__device__ float warp_max(float v) {
  for (int d = 16; d > 0; d /= 2)
    v = fmaxf(v, __shfl_xor_sync(0xffffffff, v, d));
  return v;
}

// lesson 13's kernel, unchanged
__global__ void joined(const float* x, float* y, int rows, float f) {
  int lane = threadIdx.x % 32;
  int row = blockIdx.x * (blockDim.x / 32) + threadIdx.x / 32;
  if (row >= rows) return;
  int i = row * 64 + lane;
  int last = row % 64;
  float v0 = lane > last ? -INFINITY : x[i] * f;
  float v1 = lane + 32 > last ? -INFINITY : x[i + 32] * f;
  float m = warp_max(fmaxf(v0, v1));
  v0 = expf(v0 - m);
  v1 = expf(v1 - m);
  float s = warp_sum(v0 + v1);
  y[i] = v0 / s;
  y[i + 32] = v1 / s;
}

// the way back: g slopes of the shares p, out: slopes of the scores
// s: the mean of the row's slopes, weighted by the shares
__global__ void joined_back(const float* g, const float* p, float* out,
                            int rows, float f) {
  int lane = threadIdx.x % 32;
  int row = blockIdx.x * (blockDim.x / 32) + threadIdx.x / 32;
  if (row >= rows) return;
  int i = row * 64 + lane;
  float s = warp_sum(g[i] * p[i] + g[i + 32] * p[i + 32]);
  out[i] = p[i] * (g[i] - s) * f;
  out[i + 32] = p[i + 32] * (g[i + 32] - s) * f;
}

// float32, tables of 64 x 64, and few enough numbers for an int
void check_tables(const at::Tensor& t) {
  TORCH_CHECK(t.scalar_type() == at::kFloat && t.dim() >= 2 &&
                  t.size(-1) == 64 && t.size(-2) == 64 &&
                  t.numel() <= 2147483647,
              "mine::softmax takes float32 tables (..., 64, 64), not ",
              t.scalar_type(), " ", t.sizes());
}

at::Tensor softmax_card(const at::Tensor& given, double f) {
  check_tables(given);
  at::Tensor x = given.contiguous();
  at::Tensor y = at::empty_like(x);
  if (x.numel() == 0) return y;
  CUDAGuard on(x.device());
  int rows = x.numel() / 64;
  joined<<<(rows + 7) / 8, 256, 0, getCurrentCUDAStream()>>>(
      x.const_data_ptr<float>(), y.mutable_data_ptr<float>(), rows, f);
  check_launch("mine::softmax");
  return y;
}

at::Tensor softmax_back_card(const at::Tensor& g_given,
                             const at::Tensor& p_given, double f) {
  check_tables(g_given);
  check_tables(p_given);
  TORCH_CHECK(g_given.sizes() == p_given.sizes(), "g and p differ in shape");
  at::Tensor g = g_given.contiguous(), p = p_given.contiguous();
  at::Tensor out = at::empty_like(p);
  if (p.numel() == 0) return out;
  CUDAGuard on(p.device());
  int rows = p.numel() / 64;
  joined_back<<<(rows + 7) / 8, 256, 0, getCurrentCUDAStream()>>>(
      g.const_data_ptr<float>(), p.const_data_ptr<float>(),
      out.mutable_data_ptr<float>(), rows, f);
  check_launch("mine::softmax_back");
  return out;
}

// ------------------------------------------------------ a whole attention

// one thread block of 64 threads for each character that asks
__global__ void attend(const float* q, const float* k, const float* v,
                       float* y) {
  __shared__ float p[64];
  int t = threadIdx.x;
  int row = blockIdx.x;                  // which character asks
  int first = row / 64 * 64;             // where its window begins
  float s = 0;
  for (int c = 0; c < 64; c++) s += q[row * 64 + c] * k[(first + t) * 64 + c];
  p[t] = first + t > row ? -INFINITY : s * 0.125f;   // scale and mask
  __syncthreads();
  float m = -INFINITY, sum = 0, mix = 0;
  for (int j = 0; j < 64; j++) m = fmaxf(m, p[j]);
  for (int j = 0; j < 64; j++) {
    float e = expf(p[j] - m);
    sum += e;
    mix += e * v[(first + j) * 64 + t];
  }
  y[row * 64 + t] = mix / sum;           // thread t writes column t
}

at::Tensor attention_card(const at::Tensor& q_given, const at::Tensor& k_given,
                          const at::Tensor& v_given) {
  check_tables(q_given);
  check_tables(k_given);
  check_tables(v_given);
  TORCH_CHECK(q_given.sizes() == k_given.sizes() &&
              q_given.sizes() == v_given.sizes(), "q, k, v differ in shape");
  at::Tensor q = q_given.contiguous(), k = k_given.contiguous(),
             v = v_given.contiguous();
  at::Tensor y = at::empty_like(q);
  if (q.numel() == 0) return y;
  CUDAGuard on(q.device());
  int rows = q.numel() / 64;
  attend<<<rows, 64, 0, getCurrentCUDAStream()>>>(
      q.const_data_ptr<float>(), k.const_data_ptr<float>(),
      v.const_data_ptr<float>(), y.mutable_data_ptr<float>());
  check_launch("mine::attention");
  return y;
}

// ------------------------------------------- names, and the slot for the card

TORCH_LIBRARY(mine, m) {
  m.def("square(Tensor x) -> Tensor");
  m.def("softmax(Tensor x, float f) -> Tensor");
  m.def("softmax_back(Tensor g, Tensor p, float f) -> Tensor");
  m.def("attention(Tensor q, Tensor k, Tensor v) -> Tensor");
}
TORCH_LIBRARY_IMPL(mine, CUDA, m) {
  m.impl("square", &square_card);
  m.impl("softmax", &softmax_card);
  m.impl("softmax_back", &softmax_back_card);
  m.impl("attention", &attention_card);
}
