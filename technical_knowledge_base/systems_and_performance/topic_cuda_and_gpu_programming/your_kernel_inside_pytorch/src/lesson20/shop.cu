// WRONG on purpose: three mistakes, the combined problem of part 4
#include <c10/cuda/CUDAStream.h>
#include <torch/extension.h>

__global__ void scale(const float* x, float* y, int n, float f) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) y[i] = x[i] * f;
}

at::Tensor scale_card(const at::Tensor& x, double f) {
  TORCH_CHECK(x.scalar_type() == at::kFloat, "float32 only");
  at::Tensor y = at::empty_like(x);
  int n = x.numel();
  scale<<<(n + 255) / 256, 256>>>(
      x.const_data_ptr<float>(), y.mutable_data_ptr<float>(), n, f);
  TORCH_CHECK(cudaGetLastError() == cudaSuccess, "launch refused");
  return y;
}

TORCH_LIBRARY(shop, m) { m.def("scale(Tensor x, float f) -> Tensor"); }
TORCH_LIBRARY_IMPL(shop, CUDA, m) { m.impl("scale", &scale_card); }
