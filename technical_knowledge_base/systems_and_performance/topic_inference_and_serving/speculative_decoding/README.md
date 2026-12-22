# Speculative decoding: several tokens per read

Notion: https://app.notion.com/p/3f35c17b0d0d81e086fde85940ebac1c (child of Topic: inference-and-serving)
Site: https://khalit7.github.io/technical_knowledge_base/systems_and_performance/topic_inference_and_serving/speculative_decoding/

Lesson 10 of the inference and serving course (rebuilt in place 2026-12-22). Interactive page: `index.html`, built from `src/` (`bash src/build.sh`). Reading: how one pass of a model yields several tokens without changing its answer, on the desk (Qwen2.5-7B-Instruct, one RTX 5090): the verification pass, a draft from the 0.5B checked by hand, the accept-or-resample rule with its proof and a counting test, tokens per pass, n-gram lookup, a draft model and an EAGLE-3 head served in vLLM 0.35.0, multi-token prediction as published, and the crossover from 1 to 256 users. Advanced (A0 to A8): the earlier page, measured on an Apple M1 Pro with Qwen3 models, with four 3D stages, a movable cost model for an H100, every drafter, trees, engines and knobs, common questions. Tabs: Reading, Advanced, Drafters measured, Further reading.
Published GPU results are labelled by who measured them. Sources, scripts and compact results are in `src/` (see `src/README.md`).
