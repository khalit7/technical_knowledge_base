// "Your turn" 2: the way back that leaves the hidden places unread, beside the one of mine.cu
#include "mine_kernels.h"
__global__ void back_visible(const float* g, const float* p, float* out,
                             int rows, float f) {
  int lane = threadIdx.x % 32;
  int row = blockIdx.x * (blockDim.x / 32) + threadIdx.x / 32;
  if (row >= rows) return;
  int i = row * 64 + lane;
  int last = row % 64;
  float g0 = 0, p0 = 0, g1 = 0, p1 = 0;
  if (lane <= last) { g0 = g[i]; p0 = p[i]; }
  if (lane + 32 <= last) { g1 = g[i + 32]; p1 = p[i + 32]; }
  float s = warp_sum(g0 * p0 + g1 * p1);
  out[i] = p0 * (g0 - s) * f;
  out[i + 32] = p1 * (g1 - s) * f;
}
at::Tensor back_visible_card(const at::Tensor& g, const at::Tensor& p, double f) {
  at::Tensor out = at::empty_like(p); int rows = p.numel() / 64;
  back_visible<<<(rows + 7) / 8, 256, 0, getCurrentCUDAStream()>>>(g.const_data_ptr<float>(), p.const_data_ptr<float>(), out.mutable_data_ptr<float>(), rows, f);
  check_launch("visible"); return out;
}
TORCH_LIBRARY(visible, m) { m.def("back(Tensor g, Tensor p, float f) -> Tensor"); }
TORCH_LIBRARY_IMPL(visible, CUDA, m) { m.impl("back", &back_visible_card); }
