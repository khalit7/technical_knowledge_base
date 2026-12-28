#include "bench.h"
#define main vmain
#include "vectors.cu"
#undef main
template <int V, int R> __global__ void stay(const unsigned* codes, const float* scale, const float4* x, float* y, int rows, int cols, long long* T) {
  long long c0=clock64(); unsigned long long g0; asm volatile("mov.u64 %0, %%globaltimer;":"=l"(g0));
  int lane = threadIdx.x % 32, warps = blockDim.x / 32; const int words = cols / 8;
  for (int first = (blockIdx.x * warps + threadIdx.x / 32) * R; first < rows; first += gridDim.x * warps * R) {
    float sum[R][V]; EACH(r, R) EACH(v, V) sum[r][v] = 0;
    for (int i = lane; i < words; i += 32) {
      float w[R][8]; EACH(r, R) { int place = (first + r) * words + i; unsigned word = codes[place]; float s = scale[place / 4]; EACH(k, 8) w[r][k] = weight(word, k) * s; }
      EACH(v, V) { float4 a = x[v * (cols / 4) + i * 2], b = x[v * (cols / 4) + i * 2 + 1]; EACH(r, R) sum[r][v] += w[r][0] * a.x + w[r][1] * a.y + w[r][2] * a.z + w[r][3] * a.w + w[r][4] * b.x + w[r][5] * b.y + w[r][6] * b.z + w[r][7] * b.w; }
    }
    EACH(r, R) EACH(v, V) { float t = warp_sum(sum[r][v]); if (lane == 0) y[(first + r) * V + v] = t; }
  }
  if(threadIdx.x==0){ unsigned long long g1; asm volatile("mov.u64 %0, %%globaltimer;":"=l"(g1)); T[2*blockIdx.x]=clock64()-c0; T[2*blockIdx.x+1]=g1-g0; }
}

long long *gT;
template<int V,int R> void m(const char*n,int th=256,int K=121){ std::vector<float> ms; float t[121]; double mhz[121]; cudaEvent_t a,b; cudaEventCreate(&a);cudaEventCreate(&b); std::vector<long long> T(340);
 for(int k=0;k<K;k++){ cudaEventRecord(a); stay<V,R><<<170,th>>>(gc,gs,(float4*)gx,gy,rows,cols,gT); CHECK(cudaGetLastError()); cudaEventRecord(b); cudaEventSynchronize(b); cudaEventElapsedTime(&t[k],a,b); CHECK(cudaMemcpy(T.data(),gT,340*8,cudaMemcpyDeviceToHost)); double c=0,g=0; for(int i=0;i<170;i++){c+=T[2*i];g+=T[2*i+1];} mhz[k]=c/g*1000; }
 auto med=[](double*p,int n){std::sort(p,p+n);return p[n/2];}; double u1[21],h1[21],u2[21],h2[21]; for(int i=0;i<21;i++){u1[i]=t[i]*1000;h1[i]=mhz[i];u2[i]=t[K-21+i]*1000;h2[i]=mhz[K-21+i];}
 double A=med(u1,21),B=med(h1,21),C=med(u2,21),D=med(h2,21); printf("%-10s first 21: %5.0f us at %4.0f MHz (%.2fM ticks) | last 21: %5.0f us at %4.0f MHz (%.2fM ticks)\n",n,A,B,A*B/1e6,C,D,C*D/1e6); fflush(stdout); }
int main(){ const size_t N=1ull<<30; gx=on_card<float>(cols*64); gy=on_card<float>((size_t)rows*64); gs=on_card<float>(N/32); gc=on_card<unsigned>(N/8); gT=on_card<long long>(340);
  fill_bits(gc,N/8,1); fill_floats(gs,N/32,3,.01f); fill_floats(gx,cols*64,2,8);
  for(int i=0;i<5;i++) m<8,4>("8/4",384); for(int i=0;i<4;i++) m<16,8>("16/8"); m<16,8>("16/8 4w",128); m<16,4>("16/4 8w"); m<16,4>("16/4 12w",384); for(int i=0;i<2;i++) m<32,4>("32/4"); m<64,2>("64/2"); m<8,4>("8/4",384); }
