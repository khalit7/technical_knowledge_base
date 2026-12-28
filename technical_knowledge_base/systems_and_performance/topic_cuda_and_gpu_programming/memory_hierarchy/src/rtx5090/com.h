#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <string>
#include <algorithm>
#include <chrono>
#include <cuda_runtime.h>
#define CK(x) do{cudaError_t e=(x); if(e!=cudaSuccess) printf("  ERR %s -> %s (%s)\n",#x,cudaGetErrorName(e),cudaGetErrorString(e));}while(0)
template<class F> double med_us(F f,int reps=21,int warm=5){ cudaEvent_t a,b; cudaEventCreate(&a); cudaEventCreate(&b); std::vector<float> v;
  for(int i=0;i<reps+warm;i++){ cudaEventRecord(a); f(); cudaEventRecord(b); cudaEventSynchronize(b); float ms; cudaEventElapsedTime(&ms,a,b); if(i>=warm) v.push_back(ms*1000);} 
  cudaError_t e=cudaGetLastError(); if(e) printf("  LASTERR %s\n",cudaGetErrorString(e)); std::sort(v.begin(),v.end()); return v[v.size()/2]; }
inline double now(){ return std::chrono::duration<double,std::micro>(std::chrono::steady_clock::now().time_since_epoch()).count(); }
