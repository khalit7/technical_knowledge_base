# Visual ideas: Looped Weight-Space Programming (P-looped_weight_space_programming)

Scored as `visuals/choosing.md` says (0 to 2 per criterion, criteria 2 and 3 doubled, minus build cost). Built ones first.

| id | Visual | Score | Decision |
|---|---|---|---|
| P-looped_weight_space_programming.1 | Fig. 1, the loop on a 6 × 8 maze: residues spreading from G, pointers, the path growing from S, RD.anim, 7 steps, every frame the real state of the released weights (inputs/trace_small.json) | 17 | Built as the hero. The change over loops is the mechanism, so an animation earns its place; the frames come from the paper's own weights, not an illustration. |
| P-looped_weight_space_programming.2 | Run tab: the released maze transformer in plain JS on generated mazes of side 10 to 100, loop by loop, cell inspector, noise on the copies and the paper's weight blend | 18 | Built as the live ingredient. The architecture-paper row of paper.md suggests a trained toy; this paper releases exact weights, so the real model runs instead, checked loop by loop against our numpy pass (check_forward.mjs) and on all 1,000 Maze-Hard test mazes. A widget: never autoplays. |
| P-looped_weight_space_programming.3 | Fig. 2, the 35 hidden numbers of one cell in three groups, live values | 12 | Built. "Every number has a meaning" is the paper's central design move; the boxes make it concrete and the buffer row shows what each head copied. |
| P-looped_weight_space_programming.4 | Fig. 3, one head's scores over a 5 × 5 window, computed from the real weights, head buttons | 12 | Built. Shows exact lookup as numbers (0, −100, −200, ...), which a sentence states but does not show. |
| P-looped_weight_space_programming.5 | Fig. 4, τ(z) with the two design points and an error slider | 11 | Built. One slider answering one question (how large an error survives), the paper's Figure 2 made interactive. |
| P-looped_weight_space_programming.6 | Fig. 5, Maze-Hard bars with weights (Table 1, LDT hatched as outside Table 1) | 11 | Built. The headline comparison, with the LDT provenance visible on the figure. |
| P-looped_weight_space_programming.7 | Fig. 6, the student ladder: changed cells right against mazes solved (Table 7) | 12 | Built. The gap between one-loop accuracy and maze accuracy is the section's point and is clearest as paired bars. |
| P-looped_weight_space_programming.8 | Fig. 7, maze side against path length and loops, log-log (Table 6, Figure 9 labels) | 10 | Built. Shows loops growing with the path while the weights stay fixed. |
| P-looped_weight_space_programming.9 | Fig. 8, Table 2 bars; Fig. 9, Table 1 columns as dots; Fig. 10, Table 19 bars | 8 to 9 | Built, each beside the section that uses it. |
| P-looped_weight_space_programming.10 | The paper's Figure 9 or the blog's maze GIF embedded (CC BY 4.0 / MIT) | 6 | Rejected: Fig. 1 and the Run tab show the same wave and path live from the same weights. |
| P-looped_weight_space_programming.11 | Blend curve of the paper's Figure 8 redrawn | 5 | Rejected: only four points are printed in the text (the curve between them is only in the image); the stated points are in the prose and the blend runs live in the Run tab. |
| P-looped_weight_space_programming.12 | A "no snapping" variant of the block (τ replaced by one ReLU) in the Run tab | 4 | Rejected: it would be our own modification of the construction, and it breaks by design rather than by accumulated error; noise on the copies tests the margins honestly instead. |
| P-looped_weight_space_programming.13 | 3D view of the 35 × n hidden state over loops | 1 | Rejected: depth carries no information a flat figure lacks (the 2026-11-19 rule). |
| P-looped_weight_space_programming.14 | Training-time scatter of Figure 1 (time to weights against accuracy) | 5 | Rejected: times exist only as Figure 1's multipliers of 39 minutes; they are recomputed in the tables tab, and Fig. 5 carries the accuracy comparison. |
