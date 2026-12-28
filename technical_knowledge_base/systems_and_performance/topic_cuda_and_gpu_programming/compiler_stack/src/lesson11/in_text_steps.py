"""Lesson 11: the number of steps as an input of the launch, and written into the text of the kernel. Start it with CUDA_CACHE_PATH set to an empty folder (run.sh does).
name | ms for a new text | ms for the same text again | us for a launch (middle of 21, the two kernels in turn, events) | largest difference"""
import time
import torch
SRC = """
extern "C" __global__ void fade(const float* x, float* y, int n%s) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) {
    float v = x[i];
    for (int k = 0; k < %s; k++) v = v * 0.99f + 0.01f;
    y[i] = v;
  }
}
"""
n = 67108864; x = torch.arange(n, device="cuda", dtype=torch.float32) % 7 * 0.5; y = torch.empty_like(x)
def build(text):
    a = time.perf_counter(); f = torch.cuda._compile_kernel(text, "fade"); return f, (time.perf_counter() - a) * 1000
build(SRC % ("", "1"))                                          # the first compilation also loads the library
K = {name: (build(text), build(text)[1], more, []) for name, text, more in (("input", SRC % (", int steps", "steps"), [500]), ("in the text", SRC % ("", "500"), []))}
def run(name): K[name][0][0](grid=(n // 256, 1, 1), block=(256, 1, 1), args=[x, y, n] + K[name][2])
for turn in range(121):
    for name in K:
        p, q = torch.cuda.Event(enable_timing=True), torch.cuda.Event(enable_timing=True); p.record(); run(name); q.record(); q.synchronize()
        if turn >= 100: K[name][3].append(p.elapsed_time(q) * 1000)
run("input"); last = y.clone(); y.fill_(-1); run("in the text"); d = (y - last).abs().max().item()
for name, (first, again, _, t) in K.items(): print(f"{name} | {first[1]:.1f} | {again:.1f} | {sorted(t)[10]:.1f} | {d:g}")
