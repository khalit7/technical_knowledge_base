#include "bench.h"
int main(){ const int r=131072, m=r*64; float *x=card(m),*a=card(m),*b=card(m),*y=card(m); CHECK(cudaMemset(x,0,m*4L));
 for(int k=0;k<4;k++){ scale<<<m/256,256>>>(x,a,m,f); mask<<<m/256,256>>>(a,b,m); softmax<<<r/8,256>>>(b,y,r);} CHECK(cudaDeviceSynchronize());
 for(int k=0;k<4;k++) joined<<<r/8,256>>>(x,y,r,f); CHECK(cudaDeviceSynchronize()); }
