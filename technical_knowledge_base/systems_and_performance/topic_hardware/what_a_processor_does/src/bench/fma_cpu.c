/* fma_cpu.c: lesson 1's multiply-add ladder on the bench's CPU (AMD Ryzen 9 9950X, Zen 5, AVX-512).
 *
 * Each thread runs CHAINS independent chains of fused multiply-adds, x = x * a + b, for a fixed number of rounds.
 * Within a chain every multiply-add needs the result of the one before (a dependency), so one chain shows the
 * latency of one multiply-add; independent chains can overlap in the pipeline, so many chains show the throughput.
 *   WIDTH 1   scalar: vfmadd231ss, one fp32 number per instruction (one lane)
 *   WIDTH 16  vector: vfmadd231ps on a 512-bit zmm register, 16 fp32 numbers per instruction (16 lanes)
 * Usage: fma_cpu <width 1|16> <chains 1..16> <threads 1..8> <seconds>
 * Prints one JSON line: multiply-adds done, wall seconds, and per-thread seconds. Threads are pinned by the caller
 * (taskset) to one physical core each; the caller reads the cores' clock while this runs (run_cpu.py).
 * Built by run_cpu.py: gcc -O2 -mavx512f -mfma -pthread (no -ffast-math, so the compiler may not reorder the chains).
 */
#define _GNU_SOURCE
#include <immintrin.h>
#include <pthread.h>
#include <sched.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

static int WIDTH, CHAINS;
static long ROUNDS;
static volatile float SINK;
static volatile float A_IN = 0.999999f, B_IN = 1e-7f;

static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + 1e-9 * t.tv_nsec; }

#define STEP16(v) v = _mm512_fmadd_ps(v, a, b)
#define STEP1(v) v = _mm_fmadd_ss(v, a, b)

/* One round = 8 multiply-adds per chain, unrolled; each chain count is compiled separately, so the loop has no branches. */
#define SPEC(N, STEP, T, SETA, SETX, RED)                                                              \
  static void run_##N##_##T(void) {                                                                   \
    T a = SETA(A_IN), b = SETA(B_IN);                                                                \
    T x[16];                                                                                         \
    for (int i = 0; i < 16; i++) x[i] = SETX(1.0f + 0.1f * i);                                       \
    for (long r = 0; r < ROUNDS; r++) {                                                              \
      _Pragma("GCC unroll 8") for (int u = 0; u < 8; u++) {                                          \
        _Pragma("GCC unroll 16") for (int c = 0; c < N; c++) STEP(x[c]);                             \
      }                                                                                              \
    }                                                                                                \
    float s = 0; for (int i = 0; i < N; i++) s += RED(x[i]);                                         \
    SINK = s;                                                                                        \
  }

#define RED16(v) _mm512_reduce_add_ps(v)
#define RED1(v) _mm_cvtss_f32(v)
typedef __m512 v16; typedef __m128 v1;
#define SPECS(T, STEP, SETA, SETX, RED) \
  SPEC(1, STEP, T, SETA, SETX, RED) SPEC(2, STEP, T, SETA, SETX, RED) SPEC(3, STEP, T, SETA, SETX, RED) \
  SPEC(4, STEP, T, SETA, SETX, RED) SPEC(6, STEP, T, SETA, SETX, RED) SPEC(8, STEP, T, SETA, SETX, RED) \
  SPEC(10, STEP, T, SETA, SETX, RED) SPEC(12, STEP, T, SETA, SETX, RED) SPEC(16, STEP, T, SETA, SETX, RED)
SPECS(v16, STEP16, _mm512_set1_ps, _mm512_set1_ps, RED16)
SPECS(v1, STEP1, _mm_set_ss, _mm_set_ss, RED1)

typedef void (*fn_t)(void);
static fn_t pick(void) {
#define P(N) if (CHAINS == N) return WIDTH == 16 ? run_##N##_v16 : run_##N##_v1;
  P(1) P(2) P(3) P(4) P(6) P(8) P(10) P(12) P(16)
  fprintf(stderr, "chains must be one of 1 2 3 4 6 8 10 12 16\n"); exit(2);
}

static fn_t F;
static double T_THREAD[8];
static void *worker(void *p) {
  long i = (long)p;
  double t0 = now(); F(); T_THREAD[i] = now() - t0;
  return NULL;
}

int main(int argc, char **argv) {
  if (argc < 5) { fprintf(stderr, "usage: fma_cpu width chains threads seconds\n"); return 2; }
  WIDTH = atoi(argv[1]); CHAINS = atoi(argv[2]); int threads = atoi(argv[3]); double secs = atof(argv[4]);
  F = pick();
  /* calibrate on one thread: rounds for about `secs` seconds */
  ROUNDS = 1000; double t;
  for (;;) { double t0 = now(); F(); t = now() - t0; if (t > 0.05) break; ROUNDS *= 4; }
  ROUNDS = (long)(ROUNDS * secs / t);
  pthread_t th[8];
  double t0 = now();
  for (long i = 0; i < threads; i++) pthread_create(&th[i], NULL, worker, (void *)i);
  for (int i = 0; i < threads; i++) pthread_join(th[i], NULL);
  double wall = now() - t0;
  double fmas = (double)ROUNDS * 8 * CHAINS * WIDTH * threads;
  printf("{\"width\": %d, \"chains\": %d, \"threads\": %d, \"rounds\": %ld, \"fmas\": %.0f, \"wall_s\": %.6f, \"thread_s\": [",
         WIDTH, CHAINS, threads, ROUNDS, fmas, wall);
  for (int i = 0; i < threads; i++) printf("%s%.6f", i ? ", " : "", T_THREAD[i]);
  printf("], \"sink\": %g}\n", (double)SINK);
  return 0;
}
