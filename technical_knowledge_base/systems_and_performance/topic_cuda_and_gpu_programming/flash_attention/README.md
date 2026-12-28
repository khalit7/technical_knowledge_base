# FlashAttention, step by step

Notion: https://app.notion.com/p/4445c17b0d0d818f9c95d02bd90ce100 (child of Topic: cuda-and-gpu-programming)
Site: https://khalit7.github.io/technical_knowledge_base/systems_and_performance/topic_cuda_and_gpu_programming/flash_attention/

Lesson 16 of the CUDA course (child of Topic: cuda-and-gpu-programming). Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). How attention runs without its large table: the bill of the table, online softmax by hand and in ten lines of Python, why it is exact, a kernel with tensor cores that never writes a score to memory, what it saves (bytes, not calculations), why a causal rule is free and a mask table is not, two changes that bring our kernel beside PyTorch's (each dealt piece used more often, the longest thread blocks first), and the versions 1 to 4.

Tabs: Reading; Advanced (tests of the wider kernel, all kernels at three lengths, counters, training, the kernel's name); Further reading. No child pages or video.
