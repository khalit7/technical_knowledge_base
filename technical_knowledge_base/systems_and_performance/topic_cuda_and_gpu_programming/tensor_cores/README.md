# Tensor cores

Lesson 15 of the CUDA course (child of Topic: cuda-and-gpu-programming). Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). Which instruction makes the library fast: a warp gives a tensor core two small matrices and gets 2,048 multiplications. What each of the 32 lanes must hold, the instruction as inline PTX, dealing out numbers with `ldmatrix`, the large matmul built on it, how far it is from cuBLAS and why, and number types (TF32 cuts, sums need 32 bits).

Tabs: Reading; Advanced (Hopper's and Blackwell's instructions, counters, rounds, six types, clock); Further reading. No child pages or video.

Notion: https://app.notion.com/p/4445c17b0d0d813c99b6eb2f444c0bd7 (child of Topic: cuda-and-gpu-programming)
Site: https://khalit7.github.io/technical_knowledge_base/systems_and_performance/topic_cuda_and_gpu_programming/tensor_cores/
