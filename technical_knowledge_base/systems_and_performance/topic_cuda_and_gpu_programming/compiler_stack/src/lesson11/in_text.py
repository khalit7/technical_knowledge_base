import time
import torch

source = """
extern "C" __global__ void square(const float* x, float* y, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) y[i] = x[i] * x[i];
}
"""
x = torch.arange(1000, device="cuda") * 0.5
y = torch.empty_like(x)
start = time.perf_counter()
square = torch.cuda._compile_kernel(source, "square")
print(f"compiled in {(time.perf_counter() - start) * 1000:.0f} ms")
square(grid=(4, 1, 1), block=(256, 1, 1), args=[x, y, x.numel()])
print(x[5].item(), "squared:", y[5].item())
print("wrong:", (y != x * x).sum().item())
