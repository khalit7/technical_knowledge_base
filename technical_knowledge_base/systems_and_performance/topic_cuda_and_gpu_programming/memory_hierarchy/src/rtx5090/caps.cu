#include "com.h"
#include "../kernels/m3_regcap.cu"
// 1,360 thread blocks of 128 threads (8 on each SM), 128 running sums per thread, 16 rounds: how long under the register cap given at build time?
int main(){ float*x,*y; const int g=1360,T=g*128,K=16; cudaMalloc(&x,(size_t)T*K*4); cudaMalloc(&y,(size_t)T*128*4); cudaMemset(x,0,(size_t)T*K*4); printf("%.0f us\n",med_us([&]{acc128<<<g,128>>>(x,y,K);})); }
