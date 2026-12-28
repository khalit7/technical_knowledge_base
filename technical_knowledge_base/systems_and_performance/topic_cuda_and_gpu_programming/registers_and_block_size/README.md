# Registers and thread block size

Notion: https://app.notion.com/p/4445c17b0d0d81849108d39602591c67 (child of Topic: cuda-and-gpu-programming)
Site: https://khalit7.github.io/technical_knowledge_base/systems_and_performance/topic_cuda_and_gpu_programming/registers_and_block_size/

Lesson 9 of the CUDA course (child of Topic: cuda-and-gpu-programming). Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). How many threads should run at once: the wait of a read, hiding it with other warps, what an SM has room for, occupancy, registers and spills, the rate at which thread blocks start, and how to choose a launch shape.

Tabs: Reading; Launch calculator; Advanced (launch bounds, the tail, CUDA's suggestion, calculation only, other cards); Further reading. No child pages or video.

Revised on 28 December 2026 after the first review: `matmul_patch` is introduced in words and a picture before its code; the warps needed are "at least 13 by hand, in practice about 16"; a fair table of five matmuls with the same loops; the case in which only one thread block fits on an SM (lesson 6's bill). New runs: `src/lesson9/more.cu` (`bash src/lesson9/run.sh fair load jump ends reads`).

Revised again on 28 December 2026 after the second review: section 4's hand sum is visibly the sum of section 2, with a picture (`rb-round`); "about 16 warps" holds for thread blocks that stay long, and short ones need 24 to 48 (`bash src/lesson9/run.sh short`); the table of five matmuls says which thread blocks were held down.
