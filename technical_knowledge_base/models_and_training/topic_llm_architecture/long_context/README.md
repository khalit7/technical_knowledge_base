# Long context: what breaks past the trained length, and what fixes it

Notion: https://app.notion.com/p/3fd5c17b0d0d81059ee1ce20c0326dc5
Site: https://khalit7.github.io/technical_knowledge_base/models_and_training/topic_llm_architecture/long_context/

Lesson 7 of the LLM architecture course (rebuilt 2026-12-22; was "Long context: KV cache growth and compression, local
and global attention, effective context"). One interactive page (`index.html`, built from `src/` by `sh src/build.sh`):
Reading (seven sections measured on wren and the guest, Qwen2.5-0.5B: the context window and length extrapolation,
attention's square and the cache's line, position interpolation and NTK-aware scaling, YaRN and training at length,
sliding-window and sparse attention, effective context, retrieval heads), Advanced (the older page whole, A1 to A9, with
its four 3D stages: one token's cost, decode and prefill, smaller entries, eviction and quantisation on SmolLM2-135M,
local and global layers, long prompts, the position wall on the tiny GPT, effective context, a design worked through),
KV-cache calculator (45 real models, the attention design as the variable, twelve published figures recomputed),
Further reading. How it was built and rerun: `src/README.md`.
