// what a first write is made of: nanoseconds per page, median of 21 (by the expert reviewer)
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <time.h>
#define P 10000
static double now(){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1e9+t.tv_nsec;}
static int c(const void*a,const void*b){double x=*(double*)a-*(double*)b;return x<0?-1:x>0;}
int main(){double r[4][21];volatile char s;
for(int k=0;k<21;k++){for(int m=0;m<3;m++){double t0=now();char*p=mmap(0,P*4096L,3,MAP_PRIVATE|MAP_ANONYMOUS|(m==2?MAP_POPULATE:0),-1,0);madvise(p,P*4096L,MADV_NOHUGEPAGE);double t=m==2?t0:now();
 if(m==0)for(long i=0;i<P;i++)p[i*4096]=1; if(m==1)for(long i=0;i<P;i++)s=p[i*4096];r[m][k]=(now()-t)/P;
 if(m==0){t=now();for(long i=0;i<P;i++)memset(p+i*4096,0,4096);r[3][k]=(now()-t)/P;}munmap(p,P*4096L);}}
char*n[]={"first write","first read (zero page: entry, no new frame)","MAP_POPULATE (frame+zeroing, no entry per page)","memset of a present page"};
for(int m=0;m<4;m++){qsort(r[m],21,8,c);printf("%s: %.0f ns (%.0f to %.0f)\n",n[m],r[m][10],r[m][0],r[m][20]);}}
