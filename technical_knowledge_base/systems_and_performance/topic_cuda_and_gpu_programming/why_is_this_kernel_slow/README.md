# Why is this kernel slow?

Notion: https://app.notion.com/p/4445c17b0d0d816dbec7cc471f65898a (child of Topic: cuda-and-gpu-programming)
Site: https://khalit7.github.io/technical_knowledge_base/systems_and_performance/topic_cuda_and_gpu_programming/why_is_this_kernel_slow/

Lesson 10 of the CUDA course. Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). Three kernels with the same limit and the same time, and three different causes: useless bytes, waiting at a barrier, empty lanes. Counters and the right to read them, four questions to a slow kernel, sampling, one repair at a time, the timeline and what GPU utilisation means, the next limit, and a routine from symptom to repair.

Tabs: Reading; Report reader (the profiler's full pages for the three kernels, before and after); Advanced (replay, counter names, more waiting reasons, the tool's advice against the clock); Further reading. No child pages or video.
