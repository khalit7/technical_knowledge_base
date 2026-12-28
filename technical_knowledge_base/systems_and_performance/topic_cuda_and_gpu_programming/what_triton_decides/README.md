# What Triton and torch.compile decide for you

Notion: https://app.notion.com/p/4445c17b0d0d813983c4d23c3dafffe9 (child of Topic: cuda-and-gpu-programming)
Site: https://khalit7.github.io/technical_knowledge_base/systems_and_performance/topic_cuda_and_gpu_programming/what_triton_decides/

Lesson 19 of the CUDA course (child of Topic: cuda-and-gpu-programming), in part 4. Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). Who chooses the tile: a search by hand and by `triton.autotune`, the Triton kernels that `torch.compile` writes for a layer of the GPT, the parts of its first call, what it keeps on the disk, when it searches again and when it believes the file, multiply and add in one step, and a choice made on too small data.

Tabs: Reading; Advanced (candidates per kind of kernel, the race for a matmul, switches); Further reading. No child pages or video.
