#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>

#define ROWS 16384
#define COLS 1024

int main(int argc, char **argv) {
    size_t bytes = (size_t)ROWS * COLS * sizeof(float), big = 2097152;
    char *raw = mmap(NULL, bytes + big, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    volatile float (*a)[COLS] = (void *)(((unsigned long)raw + big - 1) / big * big);   /* begins at a multiple of 2 MiB */
    madvise((void *)a, bytes, !strcmp(argv[2], "huge") ? MADV_HUGEPAGE : MADV_NOHUGEPAGE);
    for (int r = 0; r < ROWS; r++) for (int c = 0; c < COLS; c++) a[r][c] = 1;
    float sum = 0;
    if (!strcmp(argv[1], "rows"))
        for (int r = 0; r < ROWS; r++) for (int c = 0; c < COLS; c++) sum += a[r][c];
    else if (!strcmp(argv[1], "columns"))
        for (int c = 0; c < COLS; c++) for (int r = 0; r < ROWS; r++) sum += a[r][c];
    printf("%s, %s pages: sum %.0f\n", argv[1], argv[2], sum);   /* "none": only the filling, to be taken off */
    return 0;
}
