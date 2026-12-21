# Inside vLLM: the engine, step by step

Notion: https://app.notion.com/p/3c65c17b0d0d8113b976d8bcaf2c0722 (child of Topic: inference-and-serving). Lesson 6 of the inference and serving course.
Site: https://khalit7.github.io/technical_knowledge_base/systems_and_performance/topic_inference_and_serving/vllm/

HTML-only page built 2026-10-08, rebuilt 2026-10-23 to the teaching contract and on 2026-11-12 to the split layout with three 3D stages (one request through vLLM, one recorded engine step, the free queue in vLLM's own unit test): `index.html` (built by `src/build.sh`). Tabs: Reading (with the recorded scheduler stepper and the measured knob sweeps inline), Further reading.
Rebuilt 2026-12-21 as lesson 6 of the inference course: a new Reading tab pinned to vLLM 0.35.0 on the desk; the earlier Reading tab is now the Advanced tab. Tabs: Reading, Advanced, Further reading.
Sources, scripts and checks: `src/README.md`.
