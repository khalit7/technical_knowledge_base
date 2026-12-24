# Topic: rag-and-retrieval

Notion: https://app.notion.com/p/3c65c17b0d0d81b89145c37dfe8a3b0b
Site: https://khalit7.github.io/technical_knowledge_base/agents_and_retrieval/topic_rag_and_retrieval/

Interactive page: `index.html`, built from `src/` (`bash src/build.sh`). Since 2026-12-23 it is lesson 0, "Why look things up?", of a course on retrieval taught from zero: what goes wrong when a model answers from memory, what a passage changes (counted against a baseline, on public claims and on a made-up handbook), what retrieval does not fix, the two halves (finding and answering), the path from documents to a cited answer, and the course list (`src/lesson0/course.json`). Tabs: Reading (lesson 0), Advanced (the page before the course: the map of 2026-10-24 with its two 3D stages, all addresses kept), Tool map (`src/map/`), Further reading.
The course's running world (wren, SciFact) is in `src/world/`; the older pages' shared runs stay in `src/pipe`, `src/vec`, `src/agent` and `src/data`. Method: `src/README.md`.
Child pages, each in its own folder. Lessons published: search_by_words (1), judging_a_ranking (2), embedding_models (3), training_an_embedding_model (4), vector_indexes (5), compressed_and_filtered_indexes (6), retrieval_pipeline (7, Hybrid search), rerankers_and_late_interaction (8), colbert_and_splade (9), document_ingestion_and_multimodal (10), chunking (11), fixing_the_question (12), the_grounded_answer (13). Older pages, replaced by lessons one by one: agentic_retrieval, graphrag_and_structured_retrieval, rag_in_production.
