# Serving in production: a fleet of replicas

Notion: https://app.notion.com/p/3f35c17b0d0d818aa406da1f7a784c62 (child of Topic: inference-and-serving; lesson 12 of the course)
Site: https://khalit7.github.io/technical_knowledge_base/systems_and_performance/topic_inference_and_serving/llm_serving_in_production/

HTML-only page: `index.html` (built by `src/build.sh`). Tabs: Reading (the lesson: router, cache-aware routing, cold start, autoscaling, draining, multi-LoRA, signals and the bill, on two RTX 5090 replicas in vLLM 0.35.0), Advanced (the October 2026 page, measured on an Apple M1 Pro), Further reading.
Owns SLOs, goodput, capacity and cost per token for an endpoint (Advanced, A1), routing over replicas, cold starts, multi-LoRA serving. Details and rebuild: `src/README.md`.
