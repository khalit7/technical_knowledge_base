// Runs package.pt2 without Python. Build (S is the folder of the installed torch):
// g++ -O1 -std=c++20 runner.cpp -o runner -I$S/include -I$S/include/torch/csrc/api/include -L$S/lib -Wl,--no-as-needed -ltorch -ltorch_cpu -lc10 -Wl,-rpath,$S/lib
#include <torch/torch.h>
#include <torch/csrc/inductor/aoti_package/model_package_loader.h>
#include <iostream>

int main() {
  c10::InferenceMode guard;
  torch::inductor::AOTIModelPackageLoader package("package.pt2");
  auto x = torch::arange(8 * 64).remainder(65).view({8, 64});
  auto scores = package.run({x})[0];
  std::cout << scores.sizes() << " " << scores[0][0][0].item<float>() << "\n";
}
