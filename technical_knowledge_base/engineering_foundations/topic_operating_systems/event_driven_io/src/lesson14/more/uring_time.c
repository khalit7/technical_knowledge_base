#define _GNU_SOURCE
#include <fcntl.h>
#include <liburing.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>
#define BS 4096
#define D 32
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1e9+t.tv_nsec;}
static int cmp(const void*a,const void*b){double x=*(double*)a,y=*(double*)b;return(x>y)-(x<y);}
int main(int c,char**v){int fd=open(v[1],O_RDONLY);long nb=16384;char*buf=aligned_alloc(BS,BS*D);memset(buf,1,BS*D);
 int deps[]={0,1,8,32};static double r[4][41];struct io_uring ring;int q=io_uring_queue_init(D,&ring,0);if(q<0){printf("ring: %s\n",strerror(-q));return 1;}
 for(int k=-2;k<41;k++)for(int o=0;o<4;o++){int m=(o+k+4)%4;int d=deps[m];double t=now();
  if(!d){for(long i=0;i<nb;i++)if(pread(fd,buf+(i%D)*BS,BS,i*BS)!=BS)return 2;}
  else for(long i=0;i<nb;i+=d){for(int j=0;j<d;j++){struct io_uring_sqe*s=io_uring_get_sqe(&ring);io_uring_prep_read(s,fd,buf+((i+j)%D)*BS,BS,(i+j)*BS);}
   if(io_uring_submit_and_wait(&ring,d)!=d)return 3;for(int j=0;j<d;j++){struct io_uring_cqe*e;if(io_uring_wait_cqe(&ring,&e)||e->res!=BS)return 4;io_uring_cqe_seen(&ring,e);}}
  if(k>=0)r[m][k]=(now()-t)/nb;}
 for(int m=0;m<4;m++){qsort(r[m],41,sizeof(double),cmp);printf("%s %d: middle %.0f ns per 4,096-byte read (quartiles %.0f to %.0f)\n",m?"io_uring depth":"pread",deps[m],r[m][20],r[m][10],r[m][30]);}
 return 0;}
