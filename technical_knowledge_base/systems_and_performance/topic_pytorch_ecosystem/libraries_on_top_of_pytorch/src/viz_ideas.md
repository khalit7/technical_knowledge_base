# Visual ideas: built and rejected

## Lesson 24 (2026-12-24)
Built: the puzzle's six losses; the whole loop with the lines of each duty lit (stepper); the table of ticks, from least to most taken over; one step in four libraries; lengths of all slopes against the limit; the change of the loss for nine settings, five starts each; the share of each piece; the four questions as a flow.
Rejected: the 3D towers of duties in Reading (the table says it exactly; the stage stays in Advanced as `#stg-hero`); two loss curves for the puzzle (they lie on each other for two steps and look alike afterwards); a slider for the clip (the defaults lab in Advanced has it).

## The first version: Libraries on top of PyTorch: visual ideas, built and rejected

Central question: what does a training library do on top of the loop I would write, and which of its defaults change my results?

## Built

| # | Idea | Placement | Score (0-2 each: parameter to move, reproduces a fact, computable, beyond a sentence, corrects a misconception, central question, absent elsewhere, animation; build cost subtracted) | Data |
|---|---|---|---|---|
| L1 | **Defaults lab, before/after**: the plain loop against any of 10 library settings over the same 150 steps, drawn step by step, with probe loss, training loss, learning rate or gradient norm; caption per step (lr, norm, clipped or not, both losses), counters; chips to add any other run | Own tab | 2+2+2+2+2+2+2+2-1 = 15 | `defaults_lab.json` (11 real runs) |
| L2 | **Accumulation before/after animation**: the same 8 rows as 4 micro-batches, each row's share of the gradient under the mean of means against token weighting, drawn against the full batch's share, micro-batch by micro-batch, ending on the measured 59% gradient error | Reading, section 3 | 1+2+2+2+2+2+2+2-1 = 14 | `accum_lab.json` |
| L3 | **What calls what, before/after**: the recorded key calls of one run in first-seen order, stepped against the plain loop's own calls (matching calls highlighted on both sides; calls the plain loop never makes called out), with per-step call counts by kind for 15 runs | Own tab | 1+2+2+2+1+2+2+2-1 = 13 | `calls_*.json` (sys.setprofile traces) |
| L4 | Gradient norm per step against the clip line | Reading, section 2 | 0+2+2+2+2+1+2+0 = 11 | `defaults_lab.json` |
| L5 | Predict-then-reveal x 3 (same losses through the Trainer?; how often does clip 1.0 bite?; does the mean of means diverge?) | Reading, sections 1 to 3 | 0+2+2+1+2+2+1+0 = 10 | recorded runs |
| L6 | Final probe-loss bars for the 11 runs | Reading, section 2 | 0+2+2+1+1+2+1+0 = 9 | `defaults_lab.json` |
| L7 | Chooser with reasons tied to recorded facts, and a porting checklist that highlights every default that differs between two ways of training | Own tab | 2+1+2+1+2+2+2+0-1 = 11 | source-read defaults |
| L8 | torchtitan "what broke on CPU" as four stacked cards with the exact error and the smallest patch | Reading, section 6 | 0+2+2+1+2+1+2+0 = 10 | run logs |
| L9 | Tables filled from data: who divides by what (measured error), torchtitan runs, DeepSpeed stages (losses, state bytes, collectives) | Reading | 0+2+2+1+1+2+1+0 = 9 | inputs |

## Rebuild of 2026-10-23
| # | Idea | Placement | Note |
|---|---|---|---|
| L10 | **Hero: the libraries as layers** (static annotated diagram): four families by level of hand-over over PyTorch's calls, defaults that change the loss in the highlight colour | Reading, top | structure, so a static figure (teaching contract) |
| L1, L7 | Defaults lab and porting checklist moved inline (section 2); chooser moved inline (section 10) | Reading | a lab explaining one mechanism belongs beside its claim; the chooser is the concept this page owns |
| L6 | Final probe-loss bars removed | | the lab chart with its chips and the closed run table carry the same numbers |

## Rejected

- Timing each library's overhead per step: CPU-only, small, load-dependent; the lock belongs to timing pages; the call counts in L3 show the overhead's shape without a clock.
- Rebuilding the root's atlas, release timeline or the "five doors" call-stack animation: the root's Ecosystem map owns them; this page links them and adds the ordered boundary trace instead.
- A loss-curve chart of torchtitan against the running example: different models, data and vocabulary; a table of its own runs says what matters (AC changes nothing, bf16 moves the third decimal).
- FSDP2 through Accelerate: Accelerate ignores the FSDP plugin on CPU (root map), so there is nothing real to draw.
- Running Axolotl or Unsloth: pinned stacks and GPU-only dependencies; read from source and labelled.
- Animated ZeRO stage memory: theory owned by Distributed Training and the ZeRO paper page; the DeepSpeed table carries the measured bytes.

## What the methodology lacked

A rule for "defaults" pages: a default is only a fact with its version, and the strongest evidence is the same script run before and after the default (here the DeepSpeed 0.19.2 to 0.19.3 change, reproduced by toggling the key). Also: when a trace tool reports calls, say what it cannot see (C++-issued collectives), or a reader concludes DDP makes no collectives.

## 2026-11-12 (layout rollout)
- Built: Fig. 1, libraries as towers of the same eight duties (3D, from the duty table and the traces' calls per step). Fig. 2, one step's recorded calls by caller layer (3D, three modes).
- Considered and not built: towers labelled with line counts per layer (no line counts measured for these libraries; the counts would be new runs, and the duties are what the page compares); a 3D ZeRO memory scene (owned by Distributed Training); a 3D accumulation scene (rows of bars read flat).
