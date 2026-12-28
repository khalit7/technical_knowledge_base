// what happens when the line is wrong, or asks for what this card does not have. Build with -DWHAT=1 (a misspelt size) or -DWHAT=2 or 3 (an instruction of another card)
__global__ void k(float* out, unsigned x) {
  float c[4] = {};
#if WHAT == 1
  asm volatile("mma.sync.aligned.m16n8k15.row.col.f32.bf16.bf16.f32 {%0,%1,%2,%3}, {%4,%4,%4,%4}, {%4,%4}, {%0,%1,%2,%3};" : "+f"(c[0]), "+f"(c[1]), "+f"(c[2]), "+f"(c[3]) : "r"(x));
#elif WHAT == 3
  asm volatile("tcgen05.commit.cta_group::1.mbarrier::arrive::one.b64 [%0];" :: "l"(out));
#else
  asm volatile("wgmma.commit_group.sync.aligned;");
#endif
  out[threadIdx.x] = c[0];
}
int main() {}
