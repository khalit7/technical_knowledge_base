// lesson 20, Advanced: the softmax of mine.cu once more, as fast::softmax, with its rule for the way back in C++ too
// mine_kernels.h: mine.cu without its last two blocks, TORCH_LIBRARY and TORCH_LIBRARY_IMPL (run.sh cuts it out)
#include "mine_kernels.h"
#include <torch/csrc/autograd/custom_function.h>

// call an operator by its name, so that torch.compile can answer with the fake kernel
at::Tensor call_softmax(const at::Tensor& x, double f) {
  static auto op = c10::Dispatcher::singleton()
      .findSchemaOrThrow("fast::softmax", "")
      .typed<at::Tensor(const at::Tensor&, double)>();
  return op.call(x, f);
}
at::Tensor call_back(const at::Tensor& g, const at::Tensor& p, double f) {
  static auto op = c10::Dispatcher::singleton()
      .findSchemaOrThrow("fast::softmax_back", "")
      .typed<at::Tensor(const at::Tensor&, const at::Tensor&, double)>();
  return op.call(g, p, f);
}

struct SoftmaxRule : public torch::autograd::Function<SoftmaxRule> {
  static at::Tensor forward(torch::autograd::AutogradContext* ctx,
                            const at::Tensor& x, double f) {
    at::AutoDispatchBelowADInplaceOrView below;   // past the slot for slopes
    at::Tensor p = call_softmax(x, f);
    ctx->save_for_backward({p});
    ctx->saved_data["f"] = f;
    return p;
  }
  static torch::autograd::variable_list backward(
      torch::autograd::AutogradContext* ctx,
      torch::autograd::variable_list g) {
    at::Tensor p = ctx->get_saved_variables()[0];
    double f = ctx->saved_data["f"].toDouble();
    return {call_back(g[0], p, f), at::Tensor()};
  }
};

at::Tensor softmax_with_rule(const at::Tensor& x, double f) {
  return SoftmaxRule::apply(x, f);
}

TORCH_LIBRARY(fast, m) {
  m.def("softmax(Tensor x, float f) -> Tensor");
  m.def("softmax_back(Tensor g, Tensor p, float f) -> Tensor");
}
TORCH_LIBRARY_IMPL(fast, CUDA, m) {
  m.impl("softmax", &softmax_card);
  m.impl("softmax_back", &softmax_back_card);
}
TORCH_LIBRARY_IMPL(fast, Autograd, m) { m.impl("softmax", &softmax_with_rule); }
