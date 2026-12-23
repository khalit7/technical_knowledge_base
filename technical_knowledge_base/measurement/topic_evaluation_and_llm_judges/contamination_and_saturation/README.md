# Has the model seen the test? Contamination, saturation and wrong labels

Lesson 4 of the evaluation course (new page, written 2026-12-23; not yet in `pages.json` or Notion).

Child of Topic: evaluation-and-llm-judges (Notion id 3c65c17b-0d0d-8181-b351-e1b8fc6a1546). Notion id of this page: none yet.

Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). Contamination (exact, near-duplicate, paraphrase), detection with the training data (13-gram coverage) and without it (loss and min-k% gaps, the shuffled-order test, guided completion), fresh matched sets and release-date splits, saturation, wrong labels and label audits; worked on robin's planted branch l7-robin-contam and its clean siblings, with a guest model on MMLU-Redux. Tabs: Reading (the lesson), Advanced, Further reading.
