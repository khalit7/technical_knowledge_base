# Visual ideas, lesson 7

Built:
- Gold slice stepper (section 1): 80 tiles, rule-decided first, then Opus's two orders as tile halves, then the labels.
- Confusion matrix with a Claude / Qwen toggle (section 2).
- Forest plots of the change in J with paired bootstrap intervals (sections 3 and 4; section 4 shows the rerun band).
- Jury bars and the 25 pairs Claude calls for robin-grpo, grouped by the open judges' votes (section 5).
- Rogan-Gladen stepper on MT-Bench: raw, gold slice grid, corrected with interval, truth, labels alone (section 6).
- Break-even curve: the corrected rate's standard error against q with the labels-alone line (section 8).

Not built (ideas for later):
- The old lesson 6 Advanced calibration lab (slice-size slider, 200 redraws, width against slice size) could be ported here as a lab tab; its code is in `llm_as_judge/src/parts/23_js_rd_cal.js`.
- A slider for the gold slice size on robin showing how the levers' intervals shrink (needs simulation, not measured).
