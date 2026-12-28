#include "com.h"
#define TID (blockIdx.x*blockDim.x+threadIdx.x)
__constant__ float ct[4096];
__global__ void cu_(float*y,int R,int m){ float a=0; int l=threadIdx.x&31; for(int r=0;r<R;r++) a+=ct[((l%m)*64+r)&4095]; y[TID]=a; }
__global__ void dyn(char*o){ extern __shared__ char s[]; s[threadIdx.x]=1; __syncthreads(); o[threadIdx.x]=s[threadIdx.x]; }
__global__ void rd(const float*a,float*o,int n){ float s=0; for(int i=TID;i<n;i+=gridDim.x*blockDim.x) s+=a[i]; o[TID]=s; }
int main(){ cudaDeviceProp p; cudaGetDeviceProperties(&p,0); printf("%s L2 %d bytes, shared per block %zu, per SM(sharedMemPerMultiprocessor) %zu, regs per SM %d, persistingL2Max %d, SMs %d, memBus %d, unifiedAddressing %d pageable %d hostPageTables %d concurrentManaged %d\n",p.name,p.l2CacheSize,p.sharedMemPerBlock,p.sharedMemPerMultiprocessor,p.regsPerMultiprocessor,p.persistingL2CacheMaxSize,p.multiProcessorCount,p.memoryBusWidth,p.unifiedAddressing,p.pageableMemoryAccess,p.pageableMemoryAccessUsesHostPageTables,p.concurrentManagedAccess);
 float*y; cudaMalloc(&y,64<<20);
 for(int m:{1,2,4,8,16,32}) printf("constant memory, %2d different addresses per warp: %.1f us\n",m,med_us([&]{cu_<<<1360,128>>>(y,512,m);}));
 cudaEvent_t a,b;(void)a;(void)b;
 for(size_t s:{(size_t)200*1024,(size_t)100*1024,(size_t)99*1024}){ cudaError_t e=cudaFuncSetAttribute(dyn,cudaFuncAttributeMaxDynamicSharedMemorySize,s); printf("set max dynamic %zu: %s; ",s,cudaGetErrorName(e)); dyn<<<1,128,s>>>((char*)y); printf("launch: %s; ",cudaGetErrorName(cudaGetLastError())); cudaError_t e2=cudaDeviceSynchronize(); printf("sync %s\n",cudaGetErrorName(e2)); }
 // event resolution
 cudaEvent_t e0,e1; cudaEventCreate(&e0); cudaEventCreate(&e1); std::vector<float> v; for(int i=0;i<200;i++){ cudaEventRecord(e0); cudaEventRecord(e1); cudaEventSynchronize(e1); float ms; cudaEventElapsedTime(&ms,e0,e1); v.push_back(ms*1000);} std::sort(v.begin(),v.end()); printf("empty event pair us: min %.3f med %.3f max %.3f; distinct:",v[0],v[100],v[199]); { float l=-1; int k=0; for(float x:v) if(x!=l&&k++<12){printf(" %.3f",x); l=x;} } printf("\n");
 // host memory
 size_t big=256u<<20; char*pg=(char*)malloc(big); memset(pg,1,big); char*pin; cudaMallocHost(&pin,big); memset(pin,1,big); char*d; cudaMalloc(&d,big);
 auto wall=[&](auto f){ std::vector<double> t; for(int i=0;i<9;i++){ double x=now(); f(); cudaDeviceSynchronize(); t.push_back(now()-x);} std::sort(t.begin(),t.end()); return t[4]; };
 double t1=wall([&]{cudaMemcpy(d,pg,big,cudaMemcpyHostToDevice);}),t2=wall([&]{cudaMemcpy(d,pin,big,cudaMemcpyHostToDevice);}),t3=wall([&]{cudaMemcpy(pg,d,big,cudaMemcpyDeviceToHost);}),t4=wall([&]{cudaMemcpy(pin,d,big,cudaMemcpyDeviceToHost);});
 printf("256 MiB: to card pageable %.1f GB/s pinned %.1f; back pageable %.1f pinned %.1f\n",big/t1/1e3,big/t2/1e3,big/t3/1e3,big/t4/1e3);
 for(size_t s:{(size_t)4<<10,(size_t)64<<10,(size_t)1<<20,(size_t)2<<20,(size_t)4<<20,(size_t)16<<20,(size_t)64<<20}){ double r[2],q[2]; for(int k=0;k<2;k++){ std::vector<double> x,z; for(int i=0;i<15;i++){ cudaDeviceSynchronize(); double w=now(); cudaMemcpyAsync(d,k?pin:pg,s,cudaMemcpyHostToDevice,0); double w1=now(); cudaDeviceSynchronize(); x.push_back(w1-w); z.push_back(now()-w);} std::sort(x.begin(),x.end()); std::sort(z.begin(),z.end()); r[k]=x[7]; q[k]=z[7]; } printf("cudaMemcpyAsync %6zu KiB: pageable call returns after %7.1f of %7.1f us; pinned %6.1f of %7.1f us\n",s>>10,r[0],q[0],r[1],q[1]); }
 // mapped memory: is a second read of the same bytes served without the bus?
 { float*dp; cudaHostGetDevicePointer(&dp,pin,0); int n=(8<<20)/4; for(int it=0;it<4;it++){ double w=now(); rd<<<64,256>>>(dp,y,n); cudaDeviceSynchronize(); printf("mapped 8 MiB read, launch %d: %.0f us (%.1f GB/s)\n",it,now()-w,(8<<20)/(now()-w)/1e3);} for(int it=0;it<3;it++){double w=now(); rd<<<64,256>>>((float*)d,y,n); cudaDeviceSynchronize(); printf("card memory 8 MiB read: %.0f us\n",now()-w);} }
 { float*mm; cudaMallocManaged(&mm,64<<20); memset(mm,0,64<<20); for(int it=0;it<3;it++){ double w=now(); rd<<<1024,256>>>(mm,y,(64<<20)/4); cudaDeviceSynchronize(); printf("managed 64 MiB, launch %d: %.0f us\n",it,now()-w);} memset(mm,0,64<<20); double w=now(); cudaMemPrefetchAsync(mm,64<<20,cudaMemLocation{cudaMemLocationTypeDevice,0},0,0); cudaDeviceSynchronize(); double w1=now(); rd<<<1024,256>>>(mm,y,(64<<20)/4); cudaDeviceSynchronize(); printf("managed prefetch %.0f us then kernel %.0f us\n",w1-w,now()-w1);} 
 printf("%s\n",cudaGetErrorString(cudaGetLastError())); }
