# Transcoders and attribution graphs: can we draw every step from a name to a country, and check the drawing?

Lesson 12 of the interpretability course (child of Topic: interpretability). Notion: not created yet (the lead wires it at publish).
HTML-only page: `index.html`, built by `src/build.sh` (read `src/README.md`).

Per-layer transcoders trained on magpie's six feed-forward layers (3 seeds, trained and untrained), the replacement model, the local replacement model with error nodes, attribution graphs built with the lesson's own code (following Ameisen et al. 2025 and Dunefsky et al. 2024), pruning, and checks of the graphs by intervention and against the known answers of magpie's world; at scale, one graph on Qwen3-0.6B with its published transcoders.
