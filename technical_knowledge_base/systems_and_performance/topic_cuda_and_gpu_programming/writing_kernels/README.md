# Sums and softmax

Notion: https://app.notion.com/p/3c65c17b0d0d81b9ab89c1bb7238cb6c (child of Topic: cuda-and-gpu-programming)
Site: https://khalit7.github.io/technical_knowledge_base/systems_and_performance/topic_cuda_and_gpu_programming/writing_kernels/

Lesson 12 of the course "CUDA from zero" (opens part 3). Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). Reading: halving, shuffles inside a warp, a large sum in three stages, a row for each warp, softmax in three passes and why the largest score is subtracted, LayerNorm and the shortcut that fails, tests against PyTorch, one change at a time, Thrust and CUB. All of it measured on one RTX 5090. Tabs: Reading, Advanced (the page of October and November 2026, "Writing kernels": the matmul ladder, reductions, scan, fusion, a 4-bit matrix times a vector, FlashAttention, with five 3D stages and notes from the RTX 5090), Old bench (Apple M1), Old kernels compiled, Further reading. No video.
