# Warps: 32 threads, one instruction

Notion: https://app.notion.com/p/4435c17b0d0d81ef8a29c7dfda460d86 (child of Topic: cuda-and-gpu-programming)
Site: https://khalit7.github.io/technical_knowledge_base/systems_and_performance/topic_cuda_and_gpu_programming/warps/

Lesson 3 of the CUDA course. Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). Why does an `if` cost time? The same kernel on the same numbers in two orders, one nearly twice as slow; the warp, divergence, the bill per warp, predication, loops of unequal length, three cures, and what is wrong with "never use `if`".

Tabs: Reading; Advanced (a warp instruction by instruction, SIMT and SIMD, threads with their own program counter, machine code of three ReLU kernels, all 54 settings of the live box, the Apple measurement, where divergence matters, how to find it in Nsight Compute); Further reading.
