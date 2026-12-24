# Search by meaning: embeddings and dense retrieval

Notion: https://app.notion.com/p/3c65c17b0d0d81508f99e1fa78c2bb41
Site: https://khalit7.github.io/technical_knowledge_base/agents_and_retrieval/topic_rag_and_retrieval/embedding_models/

Lesson 3 of the course on retrieval and RAG (built 2026-12-23 in place of the page "Embedding models: training, choosing and fine-tuning"). Reading: how a computer finds the passage that shares no word with the claim: embeddings, cosine similarity by hand, tokens in context, pooling, the search loop step by step and in Python, the result against BM25 on 5,183 abstracts, and the traps (the token limit, no fixed scale, the prefix, one vector for everything). Advanced: the page before the course, whole (training, negatives, a tiny fine-tune, prompts, shorter vectors, long inputs, MTEB, choosing), its sections now A1 to A13; numbers of October 2026 on an Apple M1 Pro.

Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`).
