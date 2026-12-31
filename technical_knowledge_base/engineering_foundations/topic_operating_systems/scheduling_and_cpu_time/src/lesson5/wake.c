// A program that sleeps 5 ms, 1,000 times, beside HOGS endless loops on one CPU: how late does it get the CPU after each sleep? usage: wake CPU HOGS WORK_MS
#define _GNU_SOURCE
#include <sched.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/prctl.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>
static double at(clockid_t c) { struct timespec t; clock_gettime(c, &t); return t.tv_sec * 1e3 + t.tv_nsec / 1e6; }
static int cmp(const void *a, const void *b) { double x = *(double *)a - *(double *)b; return x < 0 ? -1 : x > 0; }
int main(int n, char **v) {
    if (n < 4) return 2;
    int hogs = atoi(v[2]); double work = atof(v[3]), late[1000], c0, t0; pid_t p[8]; cpu_set_t s; int k[4] = {0};
    CPU_ZERO(&s); CPU_SET(atoi(v[1]), &s); if (sched_setaffinity(0, sizeof s, &s)) return 1;
    prctl(PR_SET_TIMERSLACK, 1);
    for (int i = 0; i < hogs; i++) if (!(p[i] = fork())) { prctl(PR_SET_PDEATHSIG, SIGKILL); for (;;); }
    usleep(200000); t0 = at(CLOCK_MONOTONIC); c0 = at(CLOCK_PROCESS_CPUTIME_ID);
    for (int i = 0; i < 1000; i++) {
        double due = at(CLOCK_MONOTONIC) + 5; struct timespec t = {due / 1e3, (long)((due / 1e3 - (long)(due / 1e3)) * 1e9)};
        clock_nanosleep(CLOCK_MONOTONIC, TIMER_ABSTIME, &t, 0);
        double d = late[i] = at(CLOCK_MONOTONIC) - due; k[d < .1 ? 0 : d < 1 ? 1 : d < 3.05 ? 2 : 3]++;
        double e = at(CLOCK_PROCESS_CPUTIME_ID) + work; while (at(CLOCK_PROCESS_CPUTIME_ID) < e);
    }
    printf("%d busy programs beside it, %.2f ms of work after each sleep: of 1,000 wake-ups %d at once (< 0.1 ms), %d within 1 ms, %d within 3 ms, %d later", hogs, work, k[0], k[1], k[2], k[3]);
    qsort(late, 1000, 8, cmp); printf("; middle %.3f ms, longest %.1f ms; it used %.2f%% of the CPU\n", late[500], late[999], 100 * (at(CLOCK_PROCESS_CPUTIME_ID) - c0) / (at(CLOCK_MONOTONIC) - t0));
    for (int i = 0; i < hogs; i++) kill(p[i], SIGKILL);
    while (wait(0) > 0);
}
