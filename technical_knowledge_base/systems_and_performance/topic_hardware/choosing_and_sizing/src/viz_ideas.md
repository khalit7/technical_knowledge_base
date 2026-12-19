# Lesson 13 visuals: built and rejected

Central question: given a job, which demand binds, which chip, how many, and at what cost?

## Built
| Section | Visual | Kind | Why |
|---|---|---|---|
| The answer | Four rooflines (bench measured, H100, B200, Rubin) with six kinds of work on the H100 roof | static diagram (world's roofline) | the one question answered in one picture |
| 1 | Thirteen chips, one axis at a time (bf16, fp8, memory, bandwidth, ridge, domain, power) | bar chart with a mode switch | the axes are the point; one at a time keeps the comparison honest |
| 2 | Each step's compute and memory floors, log ms, the binding one solid | paired bars | "which binds, by how much" is the content |
| 3 | Sizing widget: a run (N, D, chip, MFU, GPUs, failures) or a fleet (bandwidth, weights, KV, batch, MBU, load, price), presets | widget | reproduces lesson 6's rows and lesson 12's goodput; the reader's own job |
| 4 | GB200 against H100 ratio peeled step by step, log scale, per-dollar hatched | bar chart | the normalisation is a sequence of divisions |
| 5 | TFLOP/s or TB/s per $/h, faded for earlier readings | bar chart with a mode switch | the axis decides the ranking |

## Rejected
- An animated walk through the sizing steps: the steps are four formulas; a widget with presets teaches more.
- A 3D chip space (FLOP/s, bandwidth, capacity): depth carries information but reads worse than one axis at a time.
- A price leaderboard as the headline: list prices on one day; shown only beside the axis they buy.
