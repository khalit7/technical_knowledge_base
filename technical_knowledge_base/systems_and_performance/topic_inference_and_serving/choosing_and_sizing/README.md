# Serving: choosing and sizing, read last

Notion: https://app.notion.com/p/43e5c17b0d0d817087c5f60548a09666 (child of Topic: inference-and-serving). The closing page of the inference and serving course.

Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). A reference for readers of lessons 0 to 12: given a model, traffic and a latency promise, which engine, which tricks, how many GPUs, at what cost per million tokens? Reading: twelve levers on one map with what each costs and when it does nothing; the order to try them and a worked problem from promise to price; vLLM, SGLang, llama.cpp and TensorRT-LLM compared; own cards against an API over a real day's load; the misreadings the course measured.

Tabs: Reading, Capacity planner, Serving simulator, Engine bench (three tools that were on the course's root), Advanced, Further reading. Data as of 22 December 2026.
