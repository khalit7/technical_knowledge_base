#include <cuda_runtime.h>
#include <nccl.h>
#include <stdio.h>
#include <stdlib.h>
#define CHECK(call) do { cudaError_t e = (call); \
  if (e != cudaSuccess) { printf("line %d: %s\n", __LINE__, \
    cudaGetErrorString(e)); exit(1); } } while (0)
#define NCHECK(call) do { ncclResult_t e = (call); \
  if (e != ncclSuccess) { printf("line %d: %s\n", __LINE__, \
    ncclGetErrorString(e)); exit(1); } } while (0)

int main() {
  float numbers[2][4] = {{2, 7, -1, 8}, {9, -4, 6, 12}};
  float* x[2];                       // an address on each card
  cudaStream_t s[2];                 // a stream on each card
  for (int card = 0; card < 2; card++) {
    CHECK(cudaSetDevice(card));      // the next calls mean this card
    CHECK(cudaMalloc(&x[card], 4 * sizeof(float)));
    CHECK(cudaMemcpy(x[card], numbers[card], 4 * sizeof(float),
                     cudaMemcpyHostToDevice));
    CHECK(cudaStreamCreate(&s[card]));
  }

  ncclComm_t comm[2];                // the group, seen from each card
  int cards[2] = {0, 1};
  NCHECK(ncclCommInitAll(comm, 2, cards));

  NCHECK(ncclGroupStart());
  for (int card = 0; card < 2; card++)
    NCHECK(ncclAllReduce(x[card], x[card], 4, ncclFloat, ncclSum,
                         comm[card], s[card]));
  NCHECK(ncclGroupEnd());

  for (int card = 0; card < 2; card++) {
    CHECK(cudaSetDevice(card));
    CHECK(cudaStreamSynchronize(s[card]));
    CHECK(cudaMemcpy(numbers[card], x[card], 4 * sizeof(float),
                     cudaMemcpyDeviceToHost));
    printf("card %d:", card);
    for (int i = 0; i < 4; i++) printf(" %g", numbers[card][i]);
    printf("\n");
  }
}
