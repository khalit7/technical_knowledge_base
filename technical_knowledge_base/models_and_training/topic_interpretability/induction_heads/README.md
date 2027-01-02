# Induction heads: how does a model copy what followed last time, and when does it learn to?

Lesson 7 of the interpretability course (child of Topic: interpretability). Notion: not created yet (the lead wires it at publish).
HTML-only page: `index.html`, built by `src/build.sh` (read `src/README.md`).

Induction heads found and tested on magpie-attn2 (5 seeds), magpie (3 seeds), the wired model and Pythia 70M, 160M and 410M: the previous-token head, the induction head (prefix matching, then copying), the scores that find them, K-composition tested path by path, and when in training they form (the phase change), with the in-context learning score beside it.
