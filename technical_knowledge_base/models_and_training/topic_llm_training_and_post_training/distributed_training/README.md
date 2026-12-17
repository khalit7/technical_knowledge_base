# Data parallelism and sharding: DDP, ZeRO and FSDP

Notion: 3c65c17b0d0d8103a916c4824abbd82e (lesson 5 of the LLM training course; renamed in pages.json and Notion 2026-12-17).
Parent: Topic: llm-training-and-post-training (lesson 5 of the LLM training course, `../src/course.md`).
Site: https://khalit7.github.io/technical_knowledge_base/models_and_training/topic_llm_training_and_post_training/distributed_training/

Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). Lesson 5 of the 2026-12-16 course: one training step shared by several GPUs that each hold the whole model, and then the model states sharded among them. Data parallelism (DDP) on robin, bit for bit equal to one GPU's accumulation; the collectives (all-reduce = reduce-scatter + all-gather) measured on our PCIe link; gradient bucketing and overlap (DDP's all-reduce did not overlap on this machine; a hand-written overlap did); ZeRO stages 1 to 3 measured per GPU on heron; FSDP training a 2.28-billion-weight model that cannot take a step on one GPU; and a sharded checkpoint (DCP) resumed bit for bit after a hard kill. Tabs: Reading, Advanced, Layout calculator, Further reading. Reading 38 min (6 more in closed asides); Advanced 15 min. Tensor, pipeline, context and expert parallelism moved to lesson 6 (`../model_parallelism/`). No child pages, databases or video.
