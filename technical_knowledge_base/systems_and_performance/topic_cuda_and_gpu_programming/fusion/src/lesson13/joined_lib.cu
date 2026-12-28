// the joined kernel of fusion.cu for Python (torch_lines.py)
#define main page_main
#include "fusion.cu"
#undef main
extern "C" void run_joined(const float* x, float* y, int r) { joined<<<(r + 7) / 8, 256>>>(x, y, r, f); }
