/* act.c: runs inside the small machine as its first program. Reads one line from the console, does that one thing, says "done". */
#define _GNU_SOURCE
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/mount.h>
#include <sys/reboot.h>
#include <sys/resource.h>
#include <sys/stat.h>
#include <sys/syscall.h>
#include <time.h>
#include <unistd.h>
static void show(const char *f, const char *key) { char b[8192]; int d = open(f, O_RDONLY), n = d < 0 ? 0 : read(d, b, sizeof b - 1); if (d >= 0) close(d); if (n > 0) { b[n] = 0; char *p = strstr(b, key); if (p) printf("%.*s\n", (int)strcspn(p, "\n"), p); } }
static double now(int c) { struct timespec t; clock_gettime(c, &t); return t.tv_sec + t.tv_nsec / 1e9; }
int main(void) {
    char w[64]; long n; static char buf[4096] __attribute__((aligned(4096))); char *mem = 0; struct rusage r;
    printf("ready\n"); fflush(stdout);
    while (scanf("%63s %ld", w, &n) == 2) {
        getrusage(RUSAGE_SELF, &r); long f0 = r.ru_minflt; double t0 = now(CLOCK_MONOTONIC), c0 = now(CLOCK_PROCESS_CPUTIME_ID);
        if (!strcmp(w, "add")) { volatile long x = 0; for (long i = 0; i < n; i++) x += i; }
        else if (!strcmp(w, "call")) for (long i = 0; i < n; i++) syscall(SYS_getppid);
        else if (!strcmp(w, "cpuid")) for (long i = 0; i < n; i++) { unsigned a = 0, b, c, d; __asm__ volatile("cpuid" : "+a"(a), "=b"(b), "=c"(c), "=d"(d)); }
        else if (!strcmp(w, "touch")) { mem = mmap(0, n * 4096, 3, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0); madvise(mem, n * 4096, MADV_NOHUGEPAGE); for (long i = 0; i < n; i++) mem[i * 4096] = 1; }
        else if (!strcmp(w, "untouch")) munmap(mem, n * 4096);
        else if (!strcmp(w, "sleep")) for (long i = 0; i < n; i++) usleep(1000);
        else if (!strcmp(w, "serial") || !strcmp(w, "virtcon")) { int d = open(w[0] == 's' ? "/dev/ttyS1" : "/dev/hvc0", O_WRONLY | O_NOCTTY); if (d < 0) perror(w); memset(buf, 'x', n); if (write(d, buf, n) != n) perror("write"); fsync(d); close(d); usleep(300000); }
        else if (!strcmp(w, "ide") || !strcmp(w, "virtio")) { int d = open(w[0] == 'i' ? "/dev/sda" : "/dev/vda", O_RDONLY | O_DIRECT); if (d < 0) perror(w); for (long i = 0; i < n; i++) if (pread(d, buf, 4096, (i * 37 % 4096) * 4096) != 4096) { perror("read"); break; } close(d); }
        else if (!strcmp(w, "stat")) show("/proc/stat", "cpu ");
        else if (!strcmp(w, "version")) show("/proc/version", "Linux");
        else if (!strcmp(w, "off")) { sync(); reboot(RB_POWER_OFF); }
        getrusage(RUSAGE_SELF, &r);
        printf("done %s %ld faults %ld clock %.3f cpu %.3f\n", w, n, r.ru_minflt - f0, now(CLOCK_MONOTONIC) - t0, now(CLOCK_PROCESS_CPUTIME_ID) - c0); fflush(stdout);
    }
    return 0;
}
