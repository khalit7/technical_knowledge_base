# LLM-graded quality, perplexity and data selection

Notion id: 4475c17b0d0d814a9741f1dcd93cc301 (pages.json; the link page under Topic: data-curation-and-datasets is made when the lesson is published).

Lesson 8 of the course on data curation and datasets (built 2026-12-28). Reading: data selection as one problem (score, sort, keep to a budget; compare at the same keep rate in tokens against random pages of the same size), LLM grading with FineWeb-Edu's rubric by a local open labeller (Qwen2.5-7B-Instruct), the labeller-then-student pattern (frozen embeddings plus a small head), perplexity filtering in three bands under a reference sparrow, importance resampling (DSIR) toward Wikipedia, gradient selection (LESS) in one short section, ensembles with Nemotron-CC's 20 buckets, and a contest of six recipes on sparrow at fixed compute; ends with a checklist and "Summary for later". Advanced: the contest on the other measures, how each recipe was built, the labeller's replies, whether the reference model remembered pages, and seven sections of the older pages (FineWeb-Edu and Nemotron-CC, the Qwen perplexity filter, DSIR's three targets, the root Quality lab's CCNet and Nemotron levels, LESS in full, the repetition calculator).

Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`).
