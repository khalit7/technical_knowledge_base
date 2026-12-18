# Visuals of lesson 0 (the Reading tab), 2026-12-18

Chosen by what each concept is (`explainer-page` choosing.md); all 2D, nothing needs depth.

| Section | Visual | Kind | Why this one |
|---|---|---|---|
| 1 GPU and host | zoom ladder (world `zoomLadder`), one rung lit per step | stepper | seven levels named in order; the course's recurring diagram |
| 2 Decode step | weights map: 24 layers and the output layer to scale by bytes | static diagram | "every token reads every weight" is a size picture |
| 3 FLOPs and peak | bf16 matmul TFLOP/s against size (world `sizePlot`) | measured chart | the peak is reached only by big work |
| 4 Memory floor | two floors and three measured times on one log axis | measured chart | the puzzle in one picture |
| 5 Launch overhead | CPU and GPU lanes, eager against graph, one time scale (world `timeline`) | static timeline | who is busy is a time-sharing picture |
| 6 Utilisation | kernels by length: count and time side by side | measured bars | many tiny kernels cost as much as the floor |
| 7 Batching | graphed step time against batch with the floor (world `sizePlot`) | measured chart | flat line, 64 times the tokens |
| 8 Communication | all-reduce time against message size, log-log (world `sizePlot`) | measured chart | fixed cost plus size over bandwidth |
| 9 Power | watts per workload against the 600 W cap, clock on each bar | measured bars | the cap and the clock in one view |
| 10 Three demands | the ladder again, rungs lit per demand | stepper | ties the demands to the levels |

Rejected: an animated timeline of the 1,205 kernels (the order is not the point, and the profiler gives no order-faithful view without counters); a 3D die (depth carries no information here; lesson 2 owns the SM); a roofline in lesson 0 (lesson 4 owns it; section 4 uses the ratio 131 instead, and the Roofline lab tab shows the bench's measured roofline).
