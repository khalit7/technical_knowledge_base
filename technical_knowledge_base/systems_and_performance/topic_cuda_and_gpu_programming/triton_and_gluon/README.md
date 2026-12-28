# Triton: think in tiles

Notion: https://app.notion.com/p/3c65c17b0d0d81729d15ed4d1a4461b3 (child of Topic: cuda-and-gpu-programming)
Site: https://khalit7.github.io/technical_knowledge_base/systems_and_performance/topic_cuda_and_gpu_programming/triton_and_gluon/

Lesson 18 of the course "CUDA from zero" (opens part 4). Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). Reading: a kernel without its threads, program and tile, the mask, softmax and the size of the tile, `tl.dot` and its TF32 trap, what the compiler wrote, when to go back to CUDA C++, and the neighbours Helion, Gluon and `torch.compile`. All of it measured on one RTX 5090 with Triton 3.9.0. Tabs: Reading, Advanced (the page of October and November 2026, "Triton and Gluon": layouts, passes, autotuning, FlashAttention, Gluon, AMD, with three 3D stages and notes from the RTX 5090), Compiler stages (4 kernels x 6 GPUs x 6 stages, Triton 3.8.0), Config explorer (tutorial 03's configurations, now with measured times for sm_120), Further reading. No video.
