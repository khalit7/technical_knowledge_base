#include <omp.h>
#include <stdio.h>
#include <time.h>
#include <stdlib.h>
static double cpu(void){struct timespec t;clock_gettime(CLOCK_PROCESS_CPUTIME_ID,&t);return t.tv_sec*1e3+t.tv_nsec/1e6;}
int cmp(const void*a,const void*b){double x=*(double*)a-*(double*)b;return x<0?-1:x>0;}
int main(int c,char**v){int n=atoi(v[1]);omp_set_num_threads(n);volatile int x=0;double r[21];
 for(int i=0;i<21;i++){
#pragma omp parallel
 {
#pragma omp atomic
 x++;}
 double a=cpu();struct timespec s={0,60000000};nanosleep(&s,0);r[i]=(cpu()-a)/(n-1);}
 qsort(r,21,sizeof(double),cmp);printf("%d threads: CPU time per waiting thread after a region: middle %.3f ms (%.3f to %.3f)\n",n,r[10],r[0],r[20]);}
