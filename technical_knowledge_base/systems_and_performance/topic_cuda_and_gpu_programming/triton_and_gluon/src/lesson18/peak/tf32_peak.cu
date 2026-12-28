#include "../../../../src/world/kit.h"
#include "../../../../src/world/stages/tensor_core.h"
__device__ inline void mmt(float (&c)[4], const float (&a)[4], float b0, float b1) {
  asm volatile("mma.sync.aligned.m16n8k8.row.col.f32.tf32.tf32.f32 {%0,%1,%2,%3}, {%4,%5,%6,%7}, {%8,%9}, {%0,%1,%2,%3};" : "+f"(c[0]),"+f"(c[1]),"+f"(c[2]),"+f"(c[3]) : "f"(a[0]),"f"(a[1]),"f"(a[2]),"f"(a[3]),"f"(b0),"f"(b1)); }
__global__ void tf(float* never, float a, float b, int rounds) { float c[8][4] = {}; float x[4]={a,a,a,a};
  for (int r=0;r<rounds;r++)
    #pragma unroll
    for (int i=0;i<8;i++) mmt(c[i],x,b,b);
  float s=0; for (auto&p:c) for(float v:p) s+=v; if (s==12345.678f) *never=s; }
__global__ void h16(float* never, unsigned a, unsigned b, int rounds) { float c[8][4] = {}; unsigned x[4]={a,a,a,a};
  for (int r=0;r<rounds;r++)
    #pragma unroll
    for (int i=0;i<8;i++) mma(c[i],x,b,b);
  float s=0; for (auto&p:c) for(float v:p) s+=v; if (s==12345.678f) *never=s; }
int main(){ float* n=on_card<float>(1); const double I=170.0*32*8*4096*8;
 for(int q=0;q<2;q++){ double t=card_ms([&]{tf<<<170*32,256>>>(n,1.f,1.f,4096);}); LAUNCHED(); printf("tf32 %.1f us  %.1f e12/s\n",t*1e3,I*2*1024/t/1e9);
 t=card_ms([&]{h16<<<170*32,256>>>(n,0x3C003C00u,0x3C003C00u,4096);}); LAUNCHED(); printf("f16 %.1f us  %.1f e12/s\n",t*1e3,I*2*2048/t/1e9);} }
