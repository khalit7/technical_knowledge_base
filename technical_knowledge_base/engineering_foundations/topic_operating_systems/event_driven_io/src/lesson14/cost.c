/* What does one question cost? N pipes, one of them with a byte in it (never read). Middle of 21 batches of poll() and of epoll_wait(), in nanoseconds per call. ./cost N */
#include <poll.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/epoll.h>
#include <sys/resource.h>
#include <time.h>
#include <unistd.h>
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec * 1e9 + t.tv_nsec; }
static int cmp(const void *a, const void *b) { double x = *(double *)a, y = *(double *)b; return (x > y) - (x < y); }
int main(int argc, char **argv) {
    int N = atoi(argv[1]), reps = N >= 1000 ? 200 : 5000, p[2]; struct rlimit rl = {30000, 30000}; setrlimit(RLIMIT_NOFILE, &rl);
    struct pollfd *f = malloc(N * sizeof *f); struct epoll_event out[16]; int ep = epoll_create1(0);
    for (int i = 0; i < N; i++) { if (pipe(p)) return 1; f[i].fd = p[0]; f[i].events = POLLIN; struct epoll_event e = {.events = EPOLLIN, .data.fd = p[0]}; epoll_ctl(ep, EPOLL_CTL_ADD, p[0], &e); if (i == N / 2 && write(p[1], "x", 1) != 1) return 1; }
    double a[21], b[21];
    for (int k = 0; k < 21; k++) {
        double t = now(); for (int j = 0; j < reps; j++) if (poll(f, N, -1) != 1) return 1; a[k] = (now() - t) / reps;
        t = now(); for (int j = 0; j < 5000; j++) if (epoll_wait(ep, out, 16, -1) != 1) return 1; b[k] = (now() - t) / 5000; }
    qsort(a, 21, sizeof *a, cmp); qsort(b, 21, sizeof *b, cmp);
    printf("N %d: poll %.0f ns (%.0f to %.0f), epoll_wait %.0f ns (%.0f to %.0f)\n", N, a[10], a[5], a[15], b[10], b[5], b[15]); return 0; }
