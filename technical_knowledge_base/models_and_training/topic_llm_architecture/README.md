# Topic: llm-architecture

Notion: https://app.notion.com/p/3fd5c17b0d0d8172b490dc9f9ac281df
Site: https://khalit7.github.io/technical_knowledge_base/models_and_training/topic_llm_architecture/

`index.html` is the whole page (read it on the site). Since 2026-12-22 its Reading tab is lesson 0 of the LLM architecture course, "One sentence through a whole model"; the older map of the field is its Advanced tab, and the other tabs are unchanged. Since 2026-11-10 it follows the split layout with one 3D stage, Fig. 1 (the decoder in one screen); details in `src/README.md`. It is built from `src/` with `sh src/build.sh` and published with the `sync-kb-github` skill.

Split out of Topic: llms on 2026-10-18: this topic owns how an LLM is built (the decoder block, attention variants, position, tokenizers, mixture of experts, normalisation and the residual stream, long context, state-space and hybrid models, families and objectives); Topic: llm-landscape owns the labs, models, benchmarks and prices.

Child pages, one folder each:
- `the_transformer_from_zero/`: Attention: what a word looks for and what it brings back (lesson 2; the older page, The transformer from zero, is its Advanced tab)
- `attention_variants/`: Attention variants: MHA, MQA, GQA, MLA, sliding window, sparse attention and sinks
- `positional_encodings/`: Positional Encodings (moved from Topic: llm-training-and-post-training)
- `tokenizers/`: Tokens: how text is cut before a model sees it (lesson 1 of the course; moved from Topic: llm-training-and-post-training)
- `mixture_of_experts/`: Mixture of experts: routers, load balancing, fine-grained and shared experts, expert parallelism
- `the_feed_forward_layer/`: The feed-forward layer: what a model knows without being told (lesson 3)
- `normalisation_residuals_and_stability/`: The residual stream and norms: why layers add, and what keeps each layer's input in check (lesson 4)
- `long_context/`: Long context: KV cache growth and compression, local and global attention, effective context
- `beyond_attention/`: Beyond attention: SSMs, Mamba, linear attention, RWKV and hybrids
- `families_and_objectives/`: Families and objectives: decoder-only, encoders, encoder-decoder, multi-token prediction, diffusion LMs
- `llm_architecture_gallery/`: LLM Architecture Gallery (rasbt) and the architectural deltas that matter (moved from Topic: llms)
