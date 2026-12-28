// Lesson 11: gives a PTX file to the driver, as text, and says what the driver answers and how long it took.
#include <chrono>
#include <cstdio>
#include <fstream>
#include <sstream>
#include <string>
#include <cuda.h>
int main(int, char** v) {
  cuInit(0); CUdevice d; CUcontext c; cuDeviceGet(&d, 0); cuDevicePrimaryCtxRetain(&c, d); cuCtxSetCurrent(c);
  std::stringstream s; s << std::ifstream(v[1]).rdbuf(); std::string text = s.str();
  char log[2000] = {0}; CUjit_option o[2] = {CU_JIT_ERROR_LOG_BUFFER, CU_JIT_ERROR_LOG_BUFFER_SIZE_BYTES}; void* w[2] = {log, (void*)(size_t)2000};
  auto t = std::chrono::steady_clock::now(); CUmodule m; CUresult r = cuModuleLoadDataEx(&m, text.c_str(), 2, o, w);
  double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t).count(); const char* say; cuGetErrorString(r, &say);
  printf("%s | %s | %.2f ms | %s\n", v[2], say, ms, log);
}
