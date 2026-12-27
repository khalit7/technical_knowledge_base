// Lessons 2 and 5: the number of a thread does not fit into an int, turns negative and passes the test "i < n". Nothing is written outside here: the kernel only notes what it would do.
#include "../kit.h"
__global__ void check(int* note, long n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x; long right = (long)blockIdx.x * blockDim.x + threadIdx.x;
  if (right == 2147483653L) { note[0] = i; note[1] = i < n; note[2] = right < n; }              // the thread whose number is 2^31 + 5
}
int main() {
  const long n = 3000000000L; int* note = on_card<int>(3); CHECK(cudaMemset(note, 0, 12)); check<<<(n + 255) / 256, 256>>>(note, n); LAUNCHED(); auto h = to_host(note, 3);
  printf("3,000,000,000 numbers (int8: 3 GB). The thread for number 2,147,483,653\n  int i = %d, and \"i < n\" is %s: it would touch memory before the array\n  long i = 2147483653, and \"i < n\" is %s\n", h[0], h[1] ? "true" : "false", h[2] ? "true" : "false");
}
