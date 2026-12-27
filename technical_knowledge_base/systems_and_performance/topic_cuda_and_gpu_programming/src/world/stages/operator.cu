// Lesson 20: two of our kernels as operators of PyTorch: scale, mask and softmax in one (with its way back), and the online attention (forward only).
// Built and called by s20_operator.py. The kernels are those of lessons 13 and 16.
#include <c10/cuda/CUDAGuard.h>
#include <torch/extension.h>
#include "attention.cu"

// scores: (..., T, T) with T a multiple of 32. Row r keeps the places 0 to r.
__global__ void causal_softmax(const float* x, float* y, long rows, int T, float f) {
  const int lane = threadIdx.x % 32; const long row = (long)blockIdx.x * (blockDim.x / 32) + threadIdx.x / 32; if (row >= rows) return;
  x += row * T; y += row * T; const int last = row % T; float m = -INFINITY, s = 0;
  for (int k = lane; k <= last; k += 32) m = fmaxf(m, x[k] * f);
  m = warp_max(m);
  for (int k = lane; k <= last; k += 32) s += expf(x[k] * f - m);
  s = 1 / warp_sum(s);
  for (int k = lane; k < T; k += 32) y[k] = k <= last ? expf(x[k] * f - m) * s : 0;
}
// the way back: slope of a score = f * p * (slope of p - the row's sum of slope * p)
__global__ void causal_softmax_back(const float* slope, const float* p, float* out, long rows, int T, float f) {
  const int lane = threadIdx.x % 32; const long row = (long)blockIdx.x * (blockDim.x / 32) + threadIdx.x / 32; if (row >= rows) return;
  slope += row * T; p += row * T; out += row * T; float s = 0;
  for (int k = lane; k < T; k += 32) s += slope[k] * p[k];
  s = warp_sum(s);
  for (int k = lane; k < T; k += 32) out[k] = f * p[k] * (slope[k] - s);
}

// between PyTorch and a kernel: look at the input, make the output, launch on PyTorch's stream, ask for the launch's error
at::Tensor softmax_op(const at::Tensor& in, double f) {
  TORCH_CHECK(in.scalar_type() == at::kFloat && in.dim() >= 2 && in.size(-1) == in.size(-2) && in.size(-1) % 32 == 0, "causal_softmax needs float32 scores (..., T, T) with T a multiple of 32");
  const at::Tensor x = in.contiguous(); at::Tensor y = at::empty_like(x); c10::cuda::CUDAGuard on(x.device()); const long rows = x.numel() / x.size(-1);
  causal_softmax<<<(rows + 7) / 8, 256, 0, c10::cuda::getCurrentCUDAStream()>>>(x.const_data_ptr<float>(), y.mutable_data_ptr<float>(), rows, x.size(-1), f);
  TORCH_CHECK(cudaGetLastError() == cudaSuccess, "launch refused"); return y;
}
at::Tensor softmax_back_op(const at::Tensor& slope_, const at::Tensor& p_, double f) {
  const at::Tensor slope = slope_.contiguous(), p = p_.contiguous(); at::Tensor out = at::empty_like(p); c10::cuda::CUDAGuard on(p.device()); const long rows = p.numel() / p.size(-1);
  causal_softmax_back<<<(rows + 7) / 8, 256, 0, c10::cuda::getCurrentCUDAStream()>>>(slope.const_data_ptr<float>(), p.const_data_ptr<float>(), out.mutable_data_ptr<float>(), rows, p.size(-1), f);
  TORCH_CHECK(cudaGetLastError() == cudaSuccess, "launch refused"); return out;
}
at::Tensor attention_op(const at::Tensor& q_, const at::Tensor& k_, const at::Tensor& v_) {   // (B, H, T, 64)
  TORCH_CHECK(q_.scalar_type() == at::kFloat && q_.dim() == 4 && q_.size(3) == 64 && q_.size(2) % 16 == 0 && k_.sizes() == q_.sizes() && v_.sizes() == q_.sizes(), "attention needs float32 (B, H, T, 64) with T a multiple of 16");
  const at::Tensor q = q_.contiguous(), k = k_.contiguous(), v = v_.contiguous(); at::Tensor out = at::empty_like(q); c10::cuda::CUDAGuard on(q.device());
  int e = attention_online(q.const_data_ptr<float>(), k.const_data_ptr<float>(), v.const_data_ptr<float>(), out.mutable_data_ptr<float>(), q.size(0) * q.size(1), q.size(2), c10::cuda::getCurrentCUDAStream());
  TORCH_CHECK(e == 0, "launch refused"); return out;
}
TORCH_LIBRARY(ours, m) { m.def("causal_softmax(Tensor scores, float f) -> Tensor"); m.def("causal_softmax_back(Tensor slope, Tensor p, float f) -> Tensor"); m.def("attention(Tensor q, Tensor k, Tensor v) -> Tensor"); }
TORCH_LIBRARY_IMPL(ours, CUDA, m) { m.impl("causal_softmax", softmax_op); m.impl("causal_softmax_back", softmax_back_op); m.impl("attention", attention_op); }
