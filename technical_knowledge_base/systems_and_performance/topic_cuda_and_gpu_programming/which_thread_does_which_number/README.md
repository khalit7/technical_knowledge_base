# Which thread does which number?

Notion: https://app.notion.com/p/4435c17b0d0d81928dc9ca03272e6c3d (child of Topic: cuda-and-gpu-programming)
Site: https://khalit7.github.io/technical_knowledge_base/systems_and_performance/topic_cuda_and_gpu_programming/which_thread_does_which_number/

Lesson 2 of the CUDA course. Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). How a thread finds its work: a kernel that adds a bias to a small GPT's scores is right for 64 columns and wrong for 43, in the first five columns only and in another count at each start. On the way to the reason: the index and the way back, the last thread block, a matrix in memory, broadcasting, .x and .y, more dimensions, an index beyond 2,147,483,647, and what the split into thread blocks costs.

Tabs: Reading; Further reading. No child pages, databases or video.
