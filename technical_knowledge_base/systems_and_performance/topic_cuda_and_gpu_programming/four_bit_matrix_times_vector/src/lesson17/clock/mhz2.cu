#include "bench.h"
#define main vmain
#include "vectors.cu"
#undef main
template <int V, int R> __global__ void timed(const unsigned* codes, const float* scale, const float4* x, float* y, int rows, int cols, long long* T) {
 long long c0=clock64(); unsigned long long g0; asm volatile("mov.u64 %0, %%globaltimer;":"=l"(g0));
  int lane = threadIdx.x % 32, first = (blockIdx.x * (blockDim.x / 32) + threadIdx.x / 32) * R; if (first >= rows) return; const int words = cols / 8;
  float sum[R][V]; EACH(r, R) EACH(v, V) sum[r][v] = 0;
  for (int i = lane; i < words; i += 32) {
    float w[R][8]; EACH(r, R) { int place = (first + r) * words + i; unsigned word = codes[place]; float s = scale[place / 4]; EACH(k, 8) w[r][k] = weight(word, k) * s; }
    EACH(v, V) { float4 a = x[v * (cols / 4) + i * 2], b = x[v * (cols / 4) + i * 2 + 1]; EACH(r, R) sum[r][v] += w[r][0] * a.x + w[r][1] * a.y + w[r][2] * a.z + w[r][3] * a.w + w[r][4] * b.x + w[r][5] * b.y + w[r][6] * b.z + w[r][7] * b.w; }
  }
  EACH(r, R) EACH(v, V) { float t = warp_sum(sum[r][v]); if (lane == 0) y[(first + r) * V + v] = t; }
 if(threadIdx.x==0){ unsigned long long g1; asm volatile("mov.u64 %0, %%globaltimer;":"=l"(g1)); T[2*blockIdx.x]=clock64()-c0; T[2*blockIdx.x+1]=g1-g0; } }
long long* gT;
template<int V,int R> double mhz(){ int B=rows/R/8; double c=0,g=0; std::vector<long long> T(2*B); for(int k=0;k<5;k++){ timed<V,R><<<B,256>>>(gc,gs,(float4*)gx,gy,rows,cols,gT); CHECK(cudaGetLastError()); CHECK(cudaMemcpy(T.data(),gT,16*B,cudaMemcpyDeviceToHost)); for(int i=0;i<B;i++){c+=T[2*i];g+=T[2*i+1];} } return c/g*1000; }
template<int V,int R> void m(){ float u=events([]{four<V,R><<<rows/R/8,256>>>(gc,gs,(float4*)gx,gy,rows,cols);}); double h=mhz<V,R>(); printf("%d/%d %5.0f us (page's kernel), clock right after %4.0f MHz, product %.2fM ticks\n",V,R,u,h,u*h/1e6); fflush(stdout); }
int main(){ const size_t N=1ull<<30; gx=on_card<float>(cols*64); gy=on_card<float>((size_t)rows*64); gs=on_card<float>(N/32); gc=on_card<unsigned>(N/8); gT=on_card<long long>(2*32768);
 fill_bits(gc,N/8,1); fill_floats(gs,N/32,3,.01f); fill_floats(gx,cols*64,2,8);
 for(int i=0;i<6;i++){ m<8,4>(); m<16,8>(); } m<1,1>(); m<32,4>(); m<64,2>(); }
