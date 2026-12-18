# Lesson 8 visuals: what each figure shows and why it has that form

| Figure | Section | Kind | Why this form |
|---|---|---|---|
| `l8-f0` step timelines | opening | static timeline (world `timeline`) | the puzzle is a sum of two durations; bars on one scale show it |
| `l8-f1` the bench as a diagram | 1 | static diagram | the topology (two links meeting at the CPU, no GPU-to-GPU wire) is the fact everything else rests on |
| `l8-f2` copy rate against size | 2 | size plot (world `sizePlot`) | pinned against pageable differs by size; four curves on a doubling axis |
| `l8-f3` alpha-beta, with a size slider | 3 | log-log plot with a widget | the model is a curve; the slider splits one message's time into its two terms |
| `l8-f4` concurrent copies | 4 | stepper on the diagram | the point is what changes as copies are added; each step is one run |
| `l8-f5` ring all-reduce on 4 GPUs | 5 | stepper (a model, labelled) | the algorithm is a sequence of states; the last step maps it to the bench's p = 2 |
| `l8-f5b` NCCL time against size | 5 | log-log plot | the floor, the slope and the protocol bump read directly |
| `l8-f6` per GPU each way | 6 | log bars | a comparison across two orders of magnitude, with DRAM for scale |
| `l8-f7` the traced step | 7 | per-ms busy chart plus timelines | shows compute and gradient sum alternating, and the bound with perfect overlap |
| `l8-ladder` | summary | zoom ladder (world) | where the lesson sits in the course |

Ideas not built: a 3D view of an HGX board (depth carries no information here); a photo of the bench's slots (no licensed image of this board); the old page's Collective simulator, linked from Advanced A5 instead of ported.
