# The residual stream and norms: why layers add, and what keeps each layer's input in check

Lesson 4 of the LLM architecture course (formerly "Normalisation, residuals and stability: pre-norm, RMSNorm, QK-norm, initialisation, loss spikes"; rebuilt in place 2026-12-22).

Notion: https://app.notion.com/p/3fd5c17b0d0d8163b50dc5e9d9240e89
Site: https://khalit7.github.io/technical_knowledge_base/models_and_training/topic_llm_architecture/normalisation_residuals_and_stability/

Child page of Topic: llm-architecture. One interactive HTML file (`index.html`), built from `src/` (see `src/README.md`).

Tabs since 2026-12-22: Reading (lesson 4: residual connection, LayerNorm and RMSNorm, pre-norm and post-norm, the stream as a shared channel, removing and swapping layers, massive activations, the relay; robin, wren and Qwen2.5-0.5B), Advanced (the older Reading described below, as A0 to A10), Stability explorer, Further reading.

Older tabs (rebuilt 2026-10-23 to the teaching contract; split layout and five 3D stages since 2026-11-09): Reading (the idea in one
sentence and a 3D hero of one block; the residual stream; norm placement drawn four ways and the stream's size under each, the learning-rate sweep and gradient by block absorbed from the root's
Block lab, DeepSeek-V4's mHC; LayerNorm against RMSNorm; attention-logit growth (a 3D replay of the probe runs) and QK-norm, soft-capping,
qk-clip; z-loss; residual init; massive activations (SmolLM2's stream in 3D); loss-spike forensics; production choices; depth, code, mistakes and interview rehearsal in
closed blocks), Stability explorer (learning rate x placement x QK-norm over recorded runs), Further reading.

Evidence: tiny-GPT runs on the topic's running example (Apple M1 Pro, MPS, same batches and seed), CPU inspection of
the checkpoints, transformers v5.20.1 code quoted by line, published results labelled.
