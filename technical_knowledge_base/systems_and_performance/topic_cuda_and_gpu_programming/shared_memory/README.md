# Shared memory: fetch once, use often

Notion: https://app.notion.com/p/4445c17b0d0d81da85e7ed5b575494ab (child of Topic: cuda-and-gpu-programming)
Site: https://khalit7.github.io/technical_knowledge_base/systems_and_performance/topic_cuda_and_gpu_programming/shared_memory/

Lesson 8 of the CUDA course (child of Topic: cuda-and-gpu-programming). Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). Why a plain matmul is right and nine times slower than the library: how often each number is asked for, tiles in shared memory, the loop with two barriers, what tiles save (requests to the caches, not bytes), the shape of the thread block, bank conflicts. With a live box that counts any matmul and says whether it may be launched. Reading 33 min plus 10 closed.

Tabs: Reading; Advanced (any size, the L1 cache, shuffled columns, fetching ahead, all counters, times from Python); Further reading. No child pages or video.
