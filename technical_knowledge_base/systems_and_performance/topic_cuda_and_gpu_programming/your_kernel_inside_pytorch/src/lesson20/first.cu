// WRONG on purpose: the launch names no stream, and the tensor is not checked
#include <torch/extension.h>

__global__ void square(const float* x, float* y, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) y[i] = x[i] * x[i];
}

at::Tensor square_card(const at::Tensor& x) {
  at::Tensor y = at::empty_like(x);
  int n = x.numel();
  square<<<(n + 255) / 256, 256>>>(
      x.const_data_ptr<float>(), y.mutable_data_ptr<float>(), n);
  cudaError_t e = cudaGetLastError();
  TORCH_CHECK(e == cudaSuccess, "square: ", cudaGetErrorString(e));
  return y;
}

TORCH_LIBRARY(first, m) { m.def("square(Tensor x) -> Tensor"); }
TORCH_LIBRARY_IMPL(first, CUDA, m) { m.impl("square", &square_card); }
