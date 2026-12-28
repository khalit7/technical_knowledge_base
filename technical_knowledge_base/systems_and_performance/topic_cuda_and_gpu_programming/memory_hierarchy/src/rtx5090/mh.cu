#include "com.h"
#include "../kernels/m4_dynidx.cu"
#include "../kernels/m7_async.cu"
#define TID (blockIdx.x*blockDim.x+threadIdx.x)
// regcap kernel under the cap given at build time is in rc.cu
__global__ void alias_shift(const float* __restrict__ a, float* __restrict__ b){ b[threadIdx.x]=a[threadIdx.x]*2; b[threadIdx.x]+=a[threadIdx.x]; }
int main(){ int*b; float*o,*a; cudaMalloc(&b,1<<30); cudaMalloc(&o,256<<20); std::vector<int> h(1<<20); for(auto&x:h)x=rand(); for(int i=0;i<256;i++) cudaMemcpy(b+((size_t)i<<20),h.data(),4<<20,cudaMemcpyHostToDevice); a=(float*)b;
 for(int g:{16,1360}){ // threads=4096 fixed by the kernel's index
  if(g==16){ printf("hist run-time index 4096 threads x 1024: %.1f us\n",med_us([&]{hist_dynamic<<<16,256>>>(b,o,1024);})); printf("hist constant index: %.1f us\n",med_us([&]{hist_select<<<16,256>>>(b,o,1024);})); }}
 cudaMemset(b,0,1<<30);
 for(int g:{1,170,1360}) for(int nt:{1024}){ printf("tiles %d, blocks %d: sync %.1f us, async2 %.1f us\n",nt,g,med_us([&]{tile_sync<<<g,256>>>((float4*)a,o,nt);}),med_us([&]{tile_async2<<<g,256>>>((float4*)a,o,nt);})); }
 float t[4]; float ini=1; cudaMemcpy(a,&ini,4,cudaMemcpyHostToDevice); alias_shift<<<1,1>>>(a,a); cudaMemcpy(t,a,4,cudaMemcpyDeviceToHost); printf("alias: x=1; b=2a; b+=a with a==b gives %g (4 without the promise broken)\n",t[0]); }
