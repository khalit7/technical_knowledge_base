# Reading memory

Notion: https://app.notion.com/p/3c65c17b0d0d814a8edef7bd21c303d3 (child of Topic: cuda-and-gpu-programming)
Site: https://khalit7.github.io/technical_knowledge_base/systems_and_performance/topic_cuda_and_gpu_programming/memory_hierarchy/

Lesson 7 of the CUDA course. Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). Why does adding up the rows of a matrix take more than twice as long as adding up its columns, with one thread for each sum? Numbers come in pieces of 32 bytes; a warp's reads are joined into as few pieces as possible; neighbouring threads should read neighbouring places; packed points against three arrays; what the L2 cache hides; reads of far places; why `.contiguous()` in PyTorch copies.

Tabs: Reading; Advanced (the shapes of the matrix, lines per cycle, all widths of the look-up; then the page of October 2026, "GPU memory hierarchy": sectors, caches, tiling, banks, registers, constant memory, asynchronous copies, host memory, roofline, with green notes from an RTX 5090); Memory instructions (every old kernel compiled); Further reading.
