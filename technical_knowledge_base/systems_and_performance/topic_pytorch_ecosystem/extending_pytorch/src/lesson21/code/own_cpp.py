from torch.utils.cpp_extension import load_inline

SOURCE = r"""
#include <torch/extension.h>

template <typename T>                         // T: float or double
void fill(const at::Tensor& in, at::Tensor& out) {
  const T* from = in.const_data_ptr<T>();     // where they begin
  T* to = out.mutable_data_ptr<T>();
  for (int64_t i = 0; i < in.numel(); i++)
    to[i] = from[i] * from[i];
}

at::Tensor square_cpu(const at::Tensor& x) {
  at::Tensor in = x.contiguous();             // one after another
  at::Tensor out = at::empty_like(in);        // no numbers yet
  if (in.scalar_type() == at::kFloat) fill<float>(in, out);
  else if (in.scalar_type() == at::kDouble) fill<double>(in, out);
  else TORCH_CHECK(false, "cpp::square takes float32 and float64, not ",
                   in.scalar_type());
  return out;
}

TORCH_LIBRARY(cpp, m) {                       // name and schema
  m.def("square(Tensor x) -> Tensor");
}
TORCH_LIBRARY_IMPL(cpp, CPU, m) {             // the slot CPU
  m.impl("square", &square_cpu);
}
"""

plain = load_inline(name="own_cpp", cpp_sources=[SOURCE],
                    functions=["square_cpu"], extra_cflags=["-O3"])
