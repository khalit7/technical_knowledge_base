#include "com.h"
#include <cuda_pipeline.h>
// one tile = 256 float4; each block walks its own tiles; W = FMAs per number between tiles. ST: 0 plain, 1..4 stages with cp.async
template<int ST,int W> __global__ void pipe(const float4* __restrict__ a,float* __restrict__ out,int nt){ __shared__ float4 s[ST?ST:1][256]; const float4*q=a+(size_t)blockIdx.x*nt*256; int t=threadIdx.x; float acc=0;
 if(ST==0){ for(int k=0;k<nt;k++){ s[0][t]=q[k*256+t]; __syncthreads(); float4 v=s[0][(t*7)&255]; for(int i=0;i<W;i++) acc=fmaf(acc,v.x,v.y); __syncthreads(); } }
 else { constexpr int S=ST?ST:1; for(int k=0;k<S-1;k++){ if(k<nt) __pipeline_memcpy_async(&s[k][t],&q[k*256+t],16); __pipeline_commit(); }
  for(int k=0;k<nt;k++){ int n=k+S-1; if(n<nt) __pipeline_memcpy_async(&s[n%S][t],&q[n*256+t],16); __pipeline_commit(); __pipeline_wait_prior(S-1); __syncthreads(); float4 v=s[k%S][(t*7)&255]; for(int i=0;i<W;i++) acc=fmaf(acc,v.x,v.y); __syncthreads(); } }
 out[blockIdx.x*256+t]=acc; }
template<int W> void go(float4*a,float*o,int g,int nt){ printf("blocks %4d, %3d FMAs per tile: plain %.0f us",g,W,med_us([&]{pipe<0,W><<<g,256>>>(a,o,nt);}));
 printf(", cp.async 1 stage %.0f, 2 stages %.0f, 3 stages %.0f, 4 stages %.0f\n",med_us([&]{pipe<1,W><<<g,256>>>(a,o,nt);}),med_us([&]{pipe<2,W><<<g,256>>>(a,o,nt);}),med_us([&]{pipe<3,W><<<g,256>>>(a,o,nt);}),med_us([&]{pipe<4,W><<<g,256>>>(a,o,nt);})); }
int main(){ float4*a; float*o; cudaMalloc(&a,(size_t)1<<30); cudaMalloc(&o,4<<20); cudaMemset(a,0,(size_t)1<<30); for(int g:{1,170,1360}){ int nt=g==1?4096:g==170?1024:128; go<1>(a,o,g,nt); go<64>(a,o,g,nt); go<256>(a,o,g,nt);} }
