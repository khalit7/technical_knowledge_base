# Model parallelism: tensor, pipeline, context and expert

Notion: 4385c17b0d0d81dfbea8f0adfb65d515 (lesson 6 of the LLM training course).
Parent: Topic: llm-training-and-post-training (lesson 6 of the LLM training course, `../src/course.md`).
Site: https://khalit7.github.io/technical_knowledge_base/models_and_training/topic_llm_training_and_post_training/model_parallelism/

Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). Lesson 6 of the 2026-12-16 course: when one sequence's work must be shared by several GPUs, the model itself is split: tensor parallelism (columns then rows, two all-reduces per block; sequence parallelism in a clause), pipeline parallelism (stages, micro-batches, the bubble), the 1F1B and interleaved schedules (DualPipe in an aside), context parallelism (balanced chunks, ring attention), expert parallelism (all-to-all dispatch and combine), and the 4D layout of Llama 3 405B. robin is split on two GPUs and checked against the whole model; Llama 3 405B and DeepSeek-V3 give the scale from their published numbers. Tabs: Reading, Advanced, Further reading. Reading 48 min (9 more in closed asides); Advanced 15 min.
