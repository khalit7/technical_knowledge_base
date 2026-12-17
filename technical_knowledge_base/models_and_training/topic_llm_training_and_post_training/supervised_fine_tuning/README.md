# Supervised fine-tuning: chat templates and loss masking

Notion: 4395c17b0d0d8180a0efc2bf2b23e1d2 (lesson 8 of the LLM training course).
Parent: Topic: llm-training-and-post-training (lesson 8 of the LLM training course, `../src/course.md`).

Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). Lesson 8 of the 2026-12-16 course: how a base model learns to answer instead of continue, on robin (the course world's 27M-parameter model): supervised fine-tuning as a stage, the chat template and its three reserved tokens, loss masking (and the run without it), SFT data (size, quality, synthetic), the SFT recipe (learning rate, batching, averaging), catastrophic forgetting (epochs, replay) and rejection-sampling fine-tuning. It takes SFT from the old Alignment page (`../alignment_sft_rlhf_dpo_rlvr`, which stays as lesson 10's folder). Tabs: Reading, Advanced, Further reading.
