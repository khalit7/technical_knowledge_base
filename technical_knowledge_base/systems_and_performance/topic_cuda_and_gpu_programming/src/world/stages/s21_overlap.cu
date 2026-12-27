// Lesson 21: eight batches, each copied to the card and then worked on. In one stream one thing happens after the other; with a second stream for the copies the next batch travels while the kernel runs.
#include "../kit.h"
__global__ void work(const float* x, float* y, int n) {                     // the sum of the squares after some rounds: long enough to be worth an overlap
  int i = blockIdx.x * blockDim.x + threadIdx.x; float v = x[i];
  for (int k = 0; k < 9000; k++) v = v * 0.999f + 0.001f;
  y[i] = v;
}

int main() {
  const int n = 1 << 24, batches = 8; const size_t bytes = 4L * n;          // 67,108,864 bytes per batch
  float *normal = (float*)malloc(bytes), *pinned, *x[2] = {on_card<float>(n), on_card<float>(n)}, *y = on_card<float>((size_t)batches * n);
  CHECK(cudaMallocHost(&pinned, batches * bytes)); auto h = numbers(n); for (int b = 0; b < batches; b++) for (int i = 0; i < n; i++) pinned[(size_t)b * n + i] = h[i] + b; std::copy(h.begin(), h.end(), normal);
  report_plain("one copy, normal memory", host_ms([&] { CHECK(cudaMemcpy(x[0], normal, bytes, cudaMemcpyHostToDevice)); CHECK(cudaDeviceSynchronize()); }, 21));
  report_plain("one copy, pinned memory", host_ms([&] { CHECK(cudaMemcpy(x[0], pinned, bytes, cudaMemcpyHostToDevice)); CHECK(cudaDeviceSynchronize()); }, 21));
  report_plain("one kernel", card_ms([&] { work<<<n / 256, 256>>>(x[0], y, n); }));

  cudaStream_t copies, kernels; CHECK(cudaStreamCreateWithFlags(&copies, cudaStreamNonBlocking)); CHECK(cudaStreamCreateWithFlags(&kernels, cudaStreamNonBlocking));
  cudaEvent_t arrived[2], used[2]; for (int k = 0; k < 2; k++) { CHECK(cudaEventCreate(&arrived[k])); CHECK(cudaEventCreate(&used[k])); }
  auto one = [&] {
    for (int b = 0; b < batches; b++) { CHECK(cudaMemcpyAsync(x[0], pinned + (size_t)b * n, bytes, cudaMemcpyHostToDevice, kernels)); work<<<n / 256, 256, 0, kernels>>>(x[0], y + (size_t)b * n, n); }
    LAUNCHED(); CHECK(cudaStreamSynchronize(kernels));
  };
  auto two = [&](bool agree) {
    for (int b = 0; b < batches; b++) {
      const int k = b % 2;                                                  // two places on the card take turns
      if (agree) CHECK(cudaStreamWaitEvent(copies, used[k]));               // do not overwrite a batch that is still being worked on
      CHECK(cudaMemcpyAsync(x[k], pinned + (size_t)b * n, bytes, cudaMemcpyHostToDevice, copies)); CHECK(cudaEventRecord(arrived[k], copies));
      if (agree) CHECK(cudaStreamWaitEvent(kernels, arrived[k]));           // do not start before the batch has arrived
      work<<<n / 256, 256, 0, kernels>>>(x[k], y + (size_t)b * n, n); CHECK(cudaEventRecord(used[k], kernels));
    }
    LAUNCHED(); CHECK(cudaStreamSynchronize(kernels)); CHECK(cudaStreamSynchronize(copies));
  };
  const size_t all = (size_t)batches * n;
  one(); auto want = to_host(y, all);
  auto wrong = [&] { auto r = to_host(y, all); size_t w = 0; for (size_t i = 0; i < all; i++) w += r[i] != want[i]; return w; };
  CHECK(cudaMemset(y, 0, 4 * all)); CHECK(cudaDeviceSynchronize()); two(true); printf("answer | two streams with events | wrong numbers %zu of %zu | against one stream\n", wrong(), all);
  CHECK(cudaMemset(y, 0, 4 * all)); CHECK(cudaDeviceSynchronize()); two(false); printf("answer | two streams WITHOUT events | wrong numbers %zu of %zu | against one stream\n", wrong(), all);
  report_plain("8 batches, one stream", host_ms(one, 21)); report_plain("8 batches, two streams with events", host_ms([&] { two(true); }, 21));
}
