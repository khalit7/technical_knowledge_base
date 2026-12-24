# Training an embedding model

Notion: https://app.notion.com/p/4405c17b0d0d816a86bbe39cda52a1b9 (child of Topic: rag-and-retrieval)
Site: https://khalit7.github.io/technical_knowledge_base/agents_and_retrieval/topic_rag_and_retrieval/training_an_embedding_model/

Lesson 4 of the course on retrieval and RAG (built 2026-12-23). Reading: training pairs, in-batch negatives, the contrastive loss by hand on a real row, one training step with what it keeps and throws away, the program, leakage through shared abstracts, fine-tuning and forgetting, batch size and why gradient accumulation does not replace it, hard and false negatives, when to train at all. Advanced: settings, every choice of negatives, gradient caching, Matryoshka's loss, a second model, written claims, averaging weights, published tables, the older run.

Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`).
