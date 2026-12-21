# Fewer bytes: quantization for serving

Lesson 8 of the inference and serving course (child of Topic: inference-and-serving). Notion: https://app.notion.com/p/43d5c17b0d0d810293f7e8661353abad. Site: https://khalit7.github.io/technical_knowledge_base/systems_and_performance/topic_inference_and_serving/quantization_for_serving/. Reading: 32 min, plus 13 in closed asides; Advanced tab 11 min.

HTML-only page, built 2026-12-21: `index.html` is the whole page, built by `src/build.sh`. Tabs: Reading (the lesson: bytes per step, the step rule, W4A16 and its kernel, W8A8 and the compute roof, the fp8 KV cache, quality on the served model), Advanced (every run in full, bytes by tensor, kernel choice, profiles, llama.cpp, the earlier probe, what was not measured), Further reading. Every number is measured on the course desk (Qwen2.5-7B-Instruct, one RTX 5090, vLLM 0.35.0 with the rebuilt kernels, llama.cpp b13525) by the scripts in `src/code/`. Sources, scripts and checks: `src/README.md`.
