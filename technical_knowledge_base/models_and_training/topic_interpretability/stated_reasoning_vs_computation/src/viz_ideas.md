# Visuals of lesson 15, built and rejected

Built (one per core idea, all 2D, drawn by `parts/23_js_it15_figs.js` from `window.IT15D`):
- s1 Chain-of-thought faithfulness: the same prompt and the same written wrong line from both models (seed 0), each answer in its model's colour, then bars of how often the written country is the answer, per seed. A real example first, because the point is that the lines look the same.
- s2 Counterfactual tests: a stepper over the five conditions (unedited, early answering, adding mistakes, paraphrasing, filler), the step list on the left; each step shows the edited prompt for one person and both models' answers, with per-seed bars for all test people. The change between conditions is the point, so a stepper.
- s2 patching: a heat map (part of the line by reading point), chips for the model; shares restored, mean of seeds, numbers in the cells.
- s3 Unverbalised influence: per-draw bars (hint against control sentence) and the end of one real switched answer, unedited.
- s4 Monitorability: stacked bars per seed (caught, missed) with false alarms as rings.
- s5 Self-reports: bars for "yes" after switched and kept answers, and self-prediction matches.
- s6 Truth probes: held-out accuracy by block for the guest, its untrained copy and the surprise baseline, the chosen block marked; inset, magpie trained against untrained.
- s7 Checks: a dot plot at the chosen block, four readers (cities probe, both-forms probe, CCS, surprise) on four kinds of statement, one dot per draw.

Rejected:
- A 3D view of the guest's activations (PCA of true and false statements): depth would carry nothing a 2D accuracy plot does not, and PCA directions are not the probe's.
- An animation of the fine-tuning: how the unfaithful model came to be is not the lesson's question.
- A diagram of concept injection and activation oracles: we did not run them; a table of claims, checks and gaps says what the reader needs.
