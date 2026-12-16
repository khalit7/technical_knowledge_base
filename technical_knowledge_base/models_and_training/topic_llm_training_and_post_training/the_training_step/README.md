# The training step: from text to one update

Notion: `4385c17b0d0d817e9dfdc0b66d44be70` (link page under Topic: llm-training-and-post-training).
Parent: Topic: llm-training-and-post-training (lesson 1 of the LLM training course, `../src/course.md`).
Site: https://khalit7.github.io/technical_knowledge_base/models_and_training/topic_llm_training_and_post_training/the_training_step/

Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). Lesson 1 of the 2026-12-16 course: one real training step of wren (the course world's 5.85M-parameter model) traced tensor by tensor: next-token prediction, packing and document masks, the cross-entropy loss, backpropagation and the gradient norm, clipping, AdamW, warmup and gradient accumulation, then the whole step line by line. Tabs: Reading, Advanced, Further reading. Reading 41 min (11 more in closed asides); Advanced 11 min.
