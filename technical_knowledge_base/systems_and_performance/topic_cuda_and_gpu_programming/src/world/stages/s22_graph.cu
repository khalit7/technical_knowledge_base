// Lesson 22: many tiny kernels, one after the other: started one by one, and recorded once as a CUDA graph and started with one call.
#include "../kit.h"
__global__ void tiny(float* x, int n) { int i = blockIdx.x * blockDim.x + threadIdx.x; if (i < n) x[i] += 1; }

int main() {
  const int n = 4096; float* x = on_card<float>(n); cudaStream_t s; CHECK(cudaStreamCreateWithFlags(&s, cudaStreamNonBlocking));
  for (int kernels : {1, 10, 100, 1000}) {
    auto launches = [&] { for (int k = 0; k < kernels; k++) tiny<<<n / 256, 256, 0, s>>>(x, n); };
    cudaGraph_t graph; cudaGraphExec_t ready;
    CHECK(cudaStreamBeginCapture(s, cudaStreamCaptureModeGlobal)); launches(); CHECK(cudaStreamEndCapture(s, &graph));   // nothing runs here: the launches are written down
    double build = host_ms([&] { CHECK(cudaGraphInstantiate(&ready, graph, 0)); }, 1);
    CHECK(cudaMemset(x, 0, 4 * n)); CHECK(cudaDeviceSynchronize()); CHECK(cudaGraphLaunch(ready, s)); CHECK(cudaStreamSynchronize(s)); auto h = to_host(x, n);
    char t[80]; snprintf(t, 80, "%d kernels in a graph", kernels); answer(t, largest_difference(h, std::vector<float>(n, kernels)), "one added per kernel");
    auto each = [&] { for (int k = 0; k < kernels; k++) { tiny<<<n / 256, 256, 0, s>>>(x, n); CHECK(cudaStreamSynchronize(s)); } };
    auto queued = [&] { launches(); CHECK(cudaStreamSynchronize(s)); }; auto recorded = [&] { CHECK(cudaGraphLaunch(ready, s)); CHECK(cudaStreamSynchronize(s)); };
    for (int r = 0; r < 50; r++) { queued(); recorded(); }
    double a = host_ms(each, 101), b = host_ms(queued, 101), c = host_ms(recorded, 101);
    snprintf(t, 80, "%d tiny kernels, waiting after each", kernels); report_plain(t, a); snprintf(t, 80, "%d tiny kernels, waiting once", kernels); report_plain(t, b); snprintf(t, 80, "%d tiny kernels, CUDA graph", kernels); report_plain(t, c);
    printf("per kernel %.2f, %.2f, %.2f µs; making the graph ready once %.1f µs\n", a / kernels * 1e3, b / kernels * 1e3, c / kernels * 1e3, build * 1e3);
    CHECK(cudaGraphExecDestroy(ready)); CHECK(cudaGraphDestroy(graph));
  }
}
