# A 4-bit matrix times one vector

Lesson 17 of the CUDA course (child of Topic: cuda-and-gpu-programming; beside the main path, may be skipped). Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). Why a kernel with weights in 4 bits does more work and is over six times faster when a model writes one token at a time: each weight used once, the limit in tokens per second, codes and scales, unpacking in a register, two different questions about right and wrong, 32, 16, 8 and 4 bits measured, why a simple kernel loses its gain from 3 vectors on and how sharing the reads of x repairs it, and what the group size costs. With a live box for models from 0.5 to 32 billion weights.

Tabs: Reading; Advanced (counters, the L1 cache and x, one to 64 vectors, other hardware); Further reading. No child pages or video. 

Notion: https://app.notion.com/p/4445c17b0d0d81d7ae38e046b948b2e1 (child of Topic: cuda-and-gpu-programming)
Site: https://khalit7.github.io/technical_knowledge_base/systems_and_performance/topic_cuda_and_gpu_programming/four_bit_matrix_times_vector/
