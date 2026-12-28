# Fusion: one kernel instead of three

Notion: https://app.notion.com/p/4445c17b0d0d81549d04f194812c50c2 (child of Topic: cuda-and-gpu-programming)
Site: https://khalit7.github.io/technical_knowledge_base/systems_and_performance/topic_cuda_and_gpu_programming/fusion/

Lesson 13 of the CUDA course (child of Topic: cuda-and-gpu-programming). Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). Why one kernel that does scale, mask and softmax is 3.5 times faster than three kernels that are each at 87 to 90 % of their limit: middle results, registers, the joined kernel, bytes and time, small and large tables, what can and cannot be joined, when joining hurts, and what PyTorch does. With a live box for chains of 2 to 6 kernels. Reading 33 min plus 11 closed.

Tabs: Reading; Advanced (counters, chains, long rows, a GELU that lost twice, last digits); Kernel lab (softmax with matmul, attention; Apple M1 Pro runs); Further reading. No child pages or video.
