// NVIDIA's own rules (cuda_occupancy.h, CUDA 13.2), without a card: how many thread blocks fit on an SM, for four kinds of cards. Output for check_calc.mjs.
#include <cstdio>
#include <initializer_list>
#include <cuda_occupancy.h>
int main() {
  struct { int cc, warps, blocks, sm, block, maxsm; } C[] = {{80, 64, 32, 164, 163, 108}, {90, 64, 32, 228, 227, 132}, {100, 64, 32, 228, 227, 148}, {120, 48, 24, 100, 99, 170}};
  for (auto& c : C) for (int regs : {8, 17, 32, 48, 56, 64, 96, 128, 139, 200, 255}) for (int smem : {0, 1000, 2048, 8192, 16384, 32768, 49152, 101376}) for (int t : {32, 64, 100, 128, 256, 384, 512, 768, 1024}) {
    cudaOccDeviceProp p; p.computeMajor = c.cc / 10; p.computeMinor = c.cc % 10; p.maxThreadsPerBlock = 1024; p.maxThreadsPerMultiprocessor = c.warps * 32; p.regsPerBlock = p.regsPerMultiprocessor = 65536; p.warpSize = 32;
    p.sharedMemPerBlock = 48 * 1024; p.sharedMemPerMultiprocessor = c.sm * 1024; p.sharedMemPerBlockOptin = c.block * 1024; p.numSms = c.maxsm; p.reservedSharedMemPerBlock = 1024;
    cudaOccFuncAttributes f; f.maxThreadsPerBlock = 1024; f.numRegs = regs; f.sharedSizeBytes = 0; f.shmemLimitConfig = FUNC_SHMEM_LIMIT_OPTIN; f.maxDynamicSharedSizeBytes = c.block * 1024; f.numBlockBarriers = 1;
    cudaOccDeviceState s; cudaOccResult r; cudaOccError e = cudaOccMaxActiveBlocksPerMultiprocessor(&r, &p, &f, &s, t, smem);
    printf("%d %d %d %d %d\n", c.cc, regs, smem, t, e == CUDA_OCC_SUCCESS ? r.activeBlocksPerMultiprocessor : 0);
  }
}
