# Post-training data II: preference pairs, checkable rewards, environments

Notion: none yet (a link page under Topic: data-curation-and-datasets is made when the lesson is published).

Lesson 17 of the course on data curation and datasets (built 2026-12-28). Reading: a preference pair shown whole and what it teaches; where pairs come from (people, a judge's ratings, a strong and a weak model: delta learning); a 7B and a 1.5B judge shown 200 UltraFeedback pairs in both orders (position and length bias measured); verifiable rewards with three checkers on the same 1,600 answers of a 1.5B model (exact string, math-verify, last number) and why DAPO-Math-17K made every answer an integer; pass rates from 8 answers per prompt and the group advantage computed by hand; difficulty filters (DAPO, OLMo 3) and the dispute about them; environments (fully synthetic, semi-synthetic, real) and why a grader must be audited before it is used. Advanced: the earlier post-training data page's rejection sampling, preference, verifiable-reward, environment and recipe sections with their figures, the course root's answer-checker table, and this lesson's run notes.

Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`).
