/* Lesson 8: the same 100 million reads, one number from each page in turn, over few or many pages. perf counts the look-ups that the TLB could not answer (dTLB-load-misses), so that the page table had to be read.
RUN: guest -t 200 -- 'sh s08_tlb.sh' */
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <sys/mman.h>

int main(int argc, char **argv) {
    long pages = atol(argv[1]), huge = atol(argv[2]), sum = 0, reads = 100000000;
    size_t bytes = pages * 4096, big = 1 << 21;
    char *raw = mmap(NULL, bytes + big, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    char *m = (char *)(((unsigned long)raw + big - 1) & ~(big - 1));       /* start at a multiple of 2 MB */
    madvise(m, bytes, huge ? MADV_HUGEPAGE : MADV_NOHUGEPAGE);
    for (long p = 0; p < pages; p++) m[p * 4096] = 1;                       /* touch every page once */
    for (long i = 0, p = 0; i < reads; i++) {
        sum += *(volatile char *)(m + p * 4096 + (p % 64) * 64);            /* another cache line in each page */
        p = (p + 4099) % pages;                                            /* a far page next */
    }
    printf("%ld pages, %ld reads\n", pages, reads);
    return sum == 42;
}
