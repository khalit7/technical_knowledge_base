# Scaling laws and compute-optimal training

Notion: 4385c17b0d0d815ab964dac30e4d3e1d (lesson 4 of the LLM training course).
Parent: Topic: llm-training-and-post-training (lesson 4 of the LLM training course, `../src/course.md`).

Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). Lesson 4 of the 2026-12-16 course: given a compute budget, how big a model and how many tokens. Seventeen runs of robin's family (pip to owl) at four budgets: C = 6ND, IsoFLOP curves, the compute-optimal frontier, a fitted L(N, D) that predicts robin-base's held-out loss, our exponents beside Chinchilla's and Kaplan's, over-training for inference (Llama 3 8B on 15T tokens), and what the loss does not predict (the Words task after the same fine-tuning). Tabs: Reading, Advanced, Further reading.
