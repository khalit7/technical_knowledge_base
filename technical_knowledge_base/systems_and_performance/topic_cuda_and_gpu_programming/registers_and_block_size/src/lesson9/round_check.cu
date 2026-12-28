#include "../../../src/world/kit.h"
#define LOOP int T=gridDim.x*blockDim.x;for(int i=blockIdx.x*blockDim.x+threadIdx.x;i<n;i+=T)
__global__ void one(const float*a,const float*b,const float*c,float*y,int n){LOOP y[i]=a[i]*a[i];}
__global__ void three(const float*a,const float*b,const float*c,float*y,int n){LOOP y[i]=a[i]+b[i]*c[i];}
__global__ void ro(const float*a,const float*b,const float*c,float*y,int n){float s=0;LOOP s+=a[i];if(s==-1)y[0]=s;}
// second and third read wait for the one before (all zero, so the index does not change)
__global__ void dep(const float*a,const float*b,const float*c,float*y,int n){LOOP{int p=i+(int)a[i];int q=p+(int)b[p];y[i]=c[q];}}
// scattered: every thread reads its own 32-byte piece
__global__ void scat(const float*a,const float*b,const float*c,float*y,int n){float s=0;int T=gridDim.x*blockDim.x;for(long long j=blockIdx.x*blockDim.x+threadIdx.x;j<n/8;j+=T)s+=a[j*8];if(s==-1)y[0]=s;}
int main(){int n=1<<28;float*a=on_card<float>(n),*b=on_card<float>(n),*c=on_card<float>(n),*y=on_card<float>(n);for(float*p:{a,b,c})CHECK(cudaMemset(p,0,4L*n));
 auto go=[&](const char*s,auto k,double bytes,double m){for(int w:{1,4,6,7,8,12,16,24}){double u=1e3*card_ms([&]{k<<<170*w,32>>>(a,b,c,y,n);},11);printf("%s | %d warps | %.0f us | round %.0f ns | %.2f TB/s\n",s,w,u,u*1e3/(m/(170.*w*32)),m/32*bytes/u/1e6);}};
 go("1 read 1 write",one,256,n);go("3 reads together, 1 write",three,512,n);go("3 reads in a chain, 1 write",dep,512,n);go("1 read, no write",ro,128,n);go("scattered, 1 read",scat,1024,n/8);}
