# What the compiler makes of it

Notion: https://app.notion.com/p/3f05c17b0d0d81ddbc00fac9e8a2ff89 (child of Topic: cuda-and-gpu-programming)
Site: https://khalit7.github.io/technical_knowledge_base/systems_and_performance/topic_cuda_and_gpu_programming/compiler_stack/

Lesson 11 of the course "CUDA from zero" (closes part 2). Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). Reading: one kernel as C++, PTX and machine code; a missing `f` that costs ten times the time, found by reading; aliasing and `__restrict__`; which card a program is for, and what the driver translates; compiling at run time; what the flags change; the recap of part 2 with a combined problem. All of it measured on one RTX 5090. Tabs: Reading, Advanced (the page of October and November 2026, "The compiler stack": all roads from a framework to machine code, four 3D stages, scoreboards, the driver's search, NVRTC, MLIR), Compiler explorer (copied from the topic's root, with this lesson's three kernels), Inside torch.compile, Further reading. No video.
