#include <string>
#include <cuda.h>
#include <cstdio>
#include <cstdlib>
#include <algorithm>
#include <vector>
#include <chrono>
#include <cstring>
#define C(x) if(CUresult r_=(x)){const char*s;cuGetErrorString(r_,&s);printf("%s: %s\n",#x,s);exit(1);}
double now(){return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();}
int main(int c,char**v){ // names: <o|w>_...  each a cubin; env ONCE: one launch each
  C(cuInit(0));CUdevice d;C(cuDeviceGet(&d,0));CUcontext x;
#if CUDA_VERSION>=13000
  C(cuCtxCreate(&x,nullptr,0,d));
#else
  C(cuCtxCreate(&x,0,d));
#endif
  const long N=1<<28;CUdeviceptr p,q;C(cuMemAlloc(&p,4*N));C(cuMemAlloc(&q,4*N));
  std::vector<float>h(N);for(long i=0;i<N;i++)h[i]=(i%1000)*.5f;C(cuMemcpyHtoD(p,h.data(),4*N));
  CUevent A,B;C(cuEventCreate(&A,0));C(cuEventCreate(&B,0));bool once=getenv("ONCE");
  for(int k=1;k<c;k++){CUmodule m;C(cuModuleLoad(&m,(std::string(v[k])+".cubin").c_str()));bool o=v[k][0]=='o';CUfunction f;C(cuModuleGetFunction(&f,m,o?"work_order":"work"));
    int s=1024;float a=.99f,b=.01f;void*ao[]={&p,&q,&a,&b,&s};void*aw[]={&p,&q,&s,&a,&b};
    auto go=[&]{C(cuLaunchKernel(f,N/256,1,1,256,1,1,0,0,o?ao:aw,0));};
    double t=0;if(!once){double z=now();while(now()-z<.4){go();C(cuCtxSynchronize());}std::vector<float>T;for(int j=0;j<21;j++){C(cuEventRecord(A,0));go();C(cuEventRecord(B,0));C(cuEventSynchronize(B));float e;C(cuEventElapsedTime(&e,A,B));T.push_back(e);}std::sort(T.begin(),T.end());t=T[10]*1000;}else{go();C(cuCtxSynchronize());}
    float r[3];C(cuMemcpyDtoH(r,q+4*100,12));printf("%-12s %8.1f us  y[100..102] %.7f %.7f %.7f\n",v[k],t,r[0],r[1],r[2]);}
}
