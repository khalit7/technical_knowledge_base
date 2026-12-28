// Where does the next array begin? Two arrays of the same size, one reserved after the other.
#include <cstdio>
#include <cuda_runtime.h>
int main() {
  for (int n : {43, 384, 400, 1000, 1024, 1088}) {
    char *a, *b;
    cudaMalloc(&a, n * sizeof(float));
    cudaMalloc(&b, n * sizeof(float));
    printf("%d numbers, %d bytes: the next array begins %ld bytes after the first\n", n, n * 4, (long)(b - a));
  }
}
