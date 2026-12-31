#define _GNU_SOURCE
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <glob.h>
#include <sys/io.h>
#include <sys/mman.h>
#include <sys/reboot.h>
#include <sys/resource.h>
#include <sys/syscall.h>
#include <sys/time.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>
static double now(int c){struct timespec t;clock_gettime(c,&t);return t.tv_sec+t.tv_nsec/1e9;}
static void line(const char*f,const char*k){char b[4096];int d=open(f,O_RDONLY),n=read(d,b,4095);close(d);if(n>0){b[n]=0;b[strcspn(b,"\n")]=0;printf("%s %s\n",k,b);}}
int main(void){char w[64];long n;struct rusage r;volatile unsigned*bar=0;
 glob_t g;if(!glob("/sys/bus/pci/devices/*/resource4",0,0,&g)){int d=open(g.gl_pathv[0],O_RDWR|O_SYNC);if(d>=0){bar=mmap(0,4096,PROT_READ|PROT_WRITE,MAP_SHARED,d,0);if(bar==MAP_FAILED)bar=0;}}
 if(ioperm(0x3f8,8,1))perror("ioperm");
 char*mem=mmap(0,10000*4096,3,MAP_PRIVATE|MAP_ANONYMOUS,-1,0);madvise(mem,10000*4096,MADV_NOHUGEPAGE);
 printf("bar %s\nready\n",bar?"mapped":"none");fflush(stdout);
 while(scanf("%63s %ld",w,&n)==2){
  if(!strcmp(w,"stat")){line("/proc/stat","S");line("/proc/self/stat","P");}
  getrusage(RUSAGE_SELF,&r);long f0=r.ru_minflt;double u0=r.ru_utime.tv_sec+r.ru_utime.tv_usec/1e6,t0=now(CLOCK_MONOTONIC),c0=now(CLOCK_PROCESS_CPUTIME_ID);
  if(!strcmp(w,"add")){volatile long x=0;for(long i=0;i<n;i++)x+=i;}
  else if(!strcmp(w,"spin")){while(now(CLOCK_MONOTONIC)-t0<n);}
  else if(!strcmp(w,"call"))for(long i=0;i<n;i++)syscall(SYS_getppid);
  else if(!strcmp(w,"fault")){for(long i=0;i<n;i++)mem[i*4096]=1;madvise(mem,n*4096,MADV_DONTNEED);}
  else if(!strcmp(w,"cpuid"))for(long i=0;i<n;i++){unsigned a=0,b,c=0,d;__asm__ volatile("cpuid":"+a"(a),"=b"(b),"+c"(c),"=d"(d));}
  else if(!strcmp(w,"port"))for(long i=0;i<n;i++)inb(0x3fd);
  else if(!strcmp(w,"mmio")&&bar)for(long i=0;i<n;i++)(void)bar[0];
  else if(!strcmp(w,"timer"))for(long i=0;i<n;i++){struct itimerval v={{0,0},{0,900+(i&1)*50}};v.it_value.tv_usec=(n-i)%2?3000:2900;setitimer(ITIMER_REAL,&v,0);struct itimerval z={{0,0},{0,0}};setitimer(ITIMER_REAL,&z,0);}
  else if(!strcmp(w,"switch")){int a[2],b[2];char c=1;if(pipe(a)||pipe(b))perror("pipe");pid_t p=fork();if(!p){for(long i=0;i<n;i++){if(read(a[0],&c,1)!=1||write(b[1],&c,1)!=1)_exit(1);}_exit(0);}for(long i=0;i<n;i++){if(write(a[1],&c,1)!=1||read(b[0],&c,1)!=1)break;}waitpid(p,0,0);close(a[0]);close(a[1]);close(b[0]);close(b[1]);}
  else if(!strcmp(w,"sleep"))for(long i=0;i<n;i++)usleep(1000);
  else if(!strcmp(w,"off")){sync();reboot(RB_POWER_OFF);}
  getrusage(RUSAGE_SELF,&r);
  printf("done %s %ld faults %ld wall %.3f cpuclock %.3f utime %.3f\n",w,n,r.ru_minflt-f0,now(CLOCK_MONOTONIC)-t0,now(CLOCK_PROCESS_CPUTIME_ID)-c0,r.ru_utime.tv_sec+r.ru_utime.tv_usec/1e6-u0);fflush(stdout);}
}
