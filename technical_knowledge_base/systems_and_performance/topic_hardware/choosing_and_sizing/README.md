# Hardware: choosing and sizing

Notion: https://www.notion.so/43b5c17b0d0d817395acef0a44b42f45 (child of Topic: hardware; a link page, created 2026-12-19)
Site: https://khalit7.github.io/technical_knowledge_base/systems_and_performance/topic_hardware/choosing_and_sizing/

Reading 31 min, plus 2 in closed asides; Chip atlas 14 min, plus 5; Sizing calculator 18 min, plus its labs (audit_pages, 2026-12-19).

Lesson 13 of the hardware course, read last: the course's synthesis and reference page (new, 2026-12-19). Given a job, which hardware, how many, and at what cost: the three demands (compute, memory traffic, communication, all paid for in power) and the one question (which demand binds, and on which roof), every chip on the same axes, which demand binds for each kind of workload, sizing a training run and a serving fleet (lesson 6's formulas, lesson 12's failure model), a vendor headline normalised step by step, dated rental prices, and the misreadings the course measured with their owning lessons. It owns the cross-lesson comparisons, the Chip atlas and the Sizing calculator (both moved here from the topic root) and the symptom table; every concept stays with its lesson. No GPU runs; bench numbers come from the course world. Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`).
