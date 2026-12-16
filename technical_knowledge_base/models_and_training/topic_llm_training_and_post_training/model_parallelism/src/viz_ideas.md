# Visual ideas, lesson 6 (Model parallelism)

Built (Reading tab, one per core idea; data from `out/*.json` through `make_data.py`):
| Section | Visual | Kind | Why this kind |
|---|---|---|---|
| Opening | Figure 0: GPUs against sequences, one sequence's activations against 80 GB | static bars | two size comparisons |
| 1 Tensor parallelism | Figure 1: robin's MLP on two GPUs, matrices to scale: column split, GELU, row split, all-reduce | stepper (autoplay once in view) | the order of the operations and where the one sum falls is the point |
| 2 Pipeline parallelism | Figure 2: 4-stage timeline, one batch against 8 micro-batches; Figure 3: robin's measured idle share against 1/(m + 1) | static timeline with a toggle; line chart | the bubble is spatial (idle boxes); the measurement checks the formula |
| 3 Schedules | Figure 4: GPipe, 1F1B, interleaved on the same 4 stages and 8 micro-batches with micro-batches held per GPU; Figure 4b: robin's measured memory; Figure 4c: p, m, v sliders | timeline toggle; bars; widget (never autoplays) | the three orders compared side by side; the formula explored for any pipeline, Llama's by default |
| 4 Context parallelism | Figure 5: the causal attention square of one window on two GPUs, balanced chunks or halves, ring steps | stepper with a toggle | who computes which block, and when, is the point |
| 5 Expert parallelism | Figure 6: tokens coloured by expert on four GPUs: dispatch, experts, combine, an uneven router | stepper | movement of tokens is the point |
| 6 The 4D layout | Figure 7: Llama 3 405B's grid (servers as stages, copies as rows) with GPU 1,234 marked, bytes and seconds per axis; layouts table | static diagram, bars, table | the nesting of the axes is spatial |
| Summary | the course pipeline with pretraining lit | world figure | where the lesson sits |

The pipeline timelines are computed in the page by the same simulator as `pipe_sim.py` (`check_page.mjs` compares them).

Not built, considered:
- A 3D mesh of 16,384 GPUs: the old page had one; the 2D grid of servers shows the same nesting with nothing hidden behind depth.
- A live in-browser run of the split: the measured runs on robin carry the equality and the costs.
- An animated DualPipe schedule: the DeepSeek-V3 page already animates it; linked from the aside and Advanced A3.
