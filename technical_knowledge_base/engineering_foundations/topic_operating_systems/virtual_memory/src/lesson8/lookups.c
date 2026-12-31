/* reads numbers from its own memory, as often as it is told; strace counts the calls, getrusage how often the CPU went into the kernel because an entry was missing (faults) */
#include <stdio.h>
#include <stdlib.h>
#include <sys/resource.h>

static long faults(void) { struct rusage u; getrusage(RUSAGE_SELF, &u); return u.ru_minflt + u.ru_majflt; }

int main(int argc, char **argv) {
    static volatile int a[4096];
    long n = atol(argv[1]), sum = 0, before = faults();
    for (long i = 0; i < n; i++) sum += a[i % 4096];
    long n_faults = faults() - before;
    printf("%ld reads, sum %ld, %ld faults\n", n, sum, n_faults);
    return 0;
}
