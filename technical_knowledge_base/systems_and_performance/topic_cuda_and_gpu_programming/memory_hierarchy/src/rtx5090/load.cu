#include "com.h"
struct P8{float x,y,z,vx,vy,vz,m,q;};
#define TID (blockIdx.x*blockDim.x+threadIdx.x)
// 2^22 threads, each one 4-byte load; result reduced to one write per thread only when flag (never true), so writes are absent
__global__ void k_stride(const float*a,float*o,int s,unsigned mask,int off,float never){ unsigned i=TID; float v=a[((i*(unsigned)s)&mask)+off]; if(v==never) o[i]=v; }
__global__ void k_perm(const float*a,float*o,float never){ unsigned i=TID; float v=a[(i&~31u)|((i*13u+5u)&31u)]; if(v==never) o[i]=v; }
__global__ void k_gather(const float*a,float*o,unsigned mask,float never){ unsigned i=TID; unsigned h=i*2654435761u; h^=h>>15; h*=2246822519u; h^=h>>13; float v=a[h&mask]; if(v==never) o[i]=v; }
__global__ void k_f4(const float4*a,float*o,float never){ unsigned i=TID; float4 v=a[i]; if(v.x+v.y+v.z+v.w==never) o[i]=v.x; }
__global__ void k_field(const P8*p,float*o){ unsigned i=TID; o[i]=p[i].x; }
__global__ void k_all8(const P8*p,float*o){ unsigned i=TID; P8 q=p[i]; o[i]=q.x+q.y+q.z+q.vx+q.vy+q.vz+q.m+q.q; }
__global__ void k_soa(const float*x,float*o){ unsigned i=TID; o[i]=x[i]; }
__global__ void k_xyz(const float*p,float*o){ unsigned i=TID; o[i]=p[3*i]+p[3*i+1]+p[3*i+2]; }
__global__ void k_xyz_soa(const float*x,const float*y,const float*z,float*o){ unsigned i=TID; o[i]=x[i]+y[i]+z[i]; }
__global__ void k_xyz4(const float4*p,float*o){ unsigned i=TID; float4 q=p[i]; o[i]=q.x+q.y+q.z; }
template<class T> __global__ void k_copy(const T*__restrict__ a,T*__restrict__ b){ unsigned i=TID; b[i]=a[i]; }
int main(int c,char**v){ bool one=c>1; size_t N=1u<<28; float*a,*o; CK(cudaMalloc(&a,N*4+4096)); CK(cudaMalloc(&o,N*4)); CK(cudaMemset(a,0,N*4+4096)); int R=one?1:21,W=one?0:5; const int T=1<<22; float nv=7;
 auto rep=[&](const char*n,double bytes,auto f){ double t=med_us(f,R,W); printf("%-28s %9.1f us  %7.1f GB/s useful\n",n,t,bytes/t/1e3); };
 int B=256; int G=T/B; unsigned m=N-1;
 for(int s:{1,2,4,8,16,32,64}) { char n[40]; sprintf(n,"stride %d floats",s); rep(n,T*4.,[&]{k_stride<<<G,B>>>(a,o,s,m,0,nv);}); }
 rep("stride 1, offset 1 float",T*4.,[&]{k_stride<<<G,B>>>(a,o,1,m,1,nv);});
 rep("permuted inside the warp",T*4.,[&]{k_perm<<<G,B>>>(a,o,nv);});
 rep("random gather over 1 GiB",T*4.,[&]{k_gather<<<G,B>>>(a,o,m,nv);});
 rep("float4 in order",T*16.,[&]{k_f4<<<G,B>>>((float4*)a,o,nv);});
 int G2=(1<<24)/B; double n2=1<<24;
 rep("AoS one field, 16M",n2*4,[&]{k_field<<<G2,B>>>((P8*)a,o);});
 rep("AoS all 8 fields, 16M",n2*32,[&]{k_all8<<<G2,B>>>((P8*)a,o);});
 rep("SoA one field, 16M",n2*4,[&]{k_soa<<<G2,B>>>(a,o);});
 rep("xyz packed [N,3], 16M",n2*12,[&]{k_xyz<<<G2,B>>>(a,o);});
 rep("xyz three arrays, 16M",n2*12,[&]{k_xyz_soa<<<G2,B>>>(a,a+(1<<25),a+(1<<26),o);});
 rep("xyz as float4, 16M",n2*12,[&]{k_xyz4<<<G2,B>>>((float4*)a,o);});
 int e=1<<26; rep("copy 256MiB float",e*8.,[&]{k_copy<<<e/B,B>>>(a,o);});
 rep("copy 256MiB float2",e*8.,[&]{k_copy<<<e/2/B,B>>>((float2*)a,(float2*)o);});
 rep("copy 256MiB float4",e*8.,[&]{k_copy<<<e/4/B,B>>>((float4*)a,(float4*)o);});
}
