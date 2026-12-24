# Hybrid search: merging words and meaning into one list

Notion: https://app.notion.com/p/3c65c17b0d0d819899fde889e1e8b782
Site: https://khalit7.github.io/technical_knowledge_base/agents_and_retrieval/topic_rag_and_retrieval/retrieval_pipeline/

Lesson 7 of the course on retrieval and RAG (built 2026-12-24 in place of the page "The retrieval pipeline: chunking, query rewriting, hybrid search, filtering"; the folder keeps its old name). Reading: how two ranked lists become one: why raw scores do not add, reciprocal rank fusion by hand, as a loop and in Python, the constant k, weighted fusion by hand, how many judged claims a weight needs, the result against each search alone and in wren's answers, when merging hurts, and which one when. Advanced: the page before the course: BM25, fusion and filters whole (A2, A4, A6); chunking, learned sparse, the query, duplicates, the prompt and measuring (A1, A3, A5, A7 to A9) are links to lessons 9, 11, 12 and 13, with the old figures and labs in closed boxes; numbers of October 2026 on an Apple M1 Pro.

Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`).
