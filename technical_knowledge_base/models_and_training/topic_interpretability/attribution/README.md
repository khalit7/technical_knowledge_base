# Attribution: can one backward pass estimate every patch, and where is it wrong?

Lesson 6 of the interpretability course (child of Topic: interpretability). Notion: not created yet (the lead wires it at publish).
HTML-only page: `index.html`, built by `src/build.sh` (read `src/README.md`).

Attribution patching run whole on magpie (3 seeds): every head and feed-forward output at every position estimated from one backward pass and compared part by part with real patches on lesson 5's pairs, both directions; where the straight-line estimate fails (LayerNorm, saturated attention, large moves early in the model) and AtP*'s repairs (QK fix, GradDrop); integrated gradients, completeness and the baseline on magpie's input tokens; all checked on the wired model, whose mechanism is known.
