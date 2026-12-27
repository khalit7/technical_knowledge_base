// Lesson 1: asking for more memory than the card has. Fills nothing for longer than a moment; frees all at the end.
#include "../kit.h"
int main() {
  size_t free_, all; std::vector<void*> got; cudaError_t e; CHECK(cudaMemGetInfo(&free_, &all)); printf("the card has %zu bytes, free %zu\n", all, free_);
  for (;;) { void* p; e = cudaMalloc(&p, 4000000000); if (e) break; got.push_back(p); }
  printf("%zu times 4,000,000,000 bytes, then: %d, %s\n", got.size(), e, cudaGetErrorString(e)); CHECK(cudaMemGetInfo(&free_, &all)); printf("free now %zu\n", free_);
  for (void* p : got) CHECK(cudaFree(p)); void* p; printf("after freeing them, the same request: %s\n", cudaGetErrorString(cudaMalloc(&p, 4000000000)));
}
