# Visual ideas for Extending PyTorch

Question the page keeps returning to: which hook keeps autograd, compile and export working, and what does it cost?

## Built
| Idea | Placement | Score (0-2: parameter, reproduces, computable, beyond prose, corrects misconception, central, new, animation) | Data |
|---|---|---|---|
| Dynamo tracing one forward: direct pybind call vs custom op, animated (before/after, same input), counters for graphs compiled and eager stretches | Reading 2.1 | 1+2+2+2+2+2+2+2 | graphs.json (dynamo.explain op lists) |
| One weight through one matmul, float32 vs Int8Weight, bytes to scale, recorded AOT op sequence | Reading 5.3 | 1+1+2+2+2+1+2+2 | derived bytes, subclasses.json |
| opcheck grid: 10 variants x 4 tests + graphs + compiled grads | Reading 1.7 | 0+2+2+2+2+2+2+0 | custom_ops*.json |
| Cache-trap table (4 processes) | Reading 2.3 | 0+2+2+2+2+2+2+0 | cache_trap.json |
| Per-call cost bars, overhead vs kernel toggle | Reading 3.2 | 1+2+2+1+2+1+1+0 | timing.json |
| Inductor wrapper code side by side | Reading 2.2 | 0+2+2+2+1+2+2+0 | op_extras.json |
| Custom-op lab: any two of ten variants side by side | own tab | 1+2+2+2+2+2+2+0 | custom_ops*.json |
| Subclass tracer: recorded calls replayed at __torch_function__ vs __torch_dispatch__ level, with phase counters and op histograms | own tab | 1+2+2+2+2+2+2+2 | subclasses.json |
| Which extension point? decision tree ending in skeleton, checks and measured evidence | own tab | 1+0+2+1+1+2+2+0 | all |
| Real subclasses taken apart (inner tensors, bytes) | Reading 5.5 | 0+2+2+1+1+1+2+0 | real_subclasses.json |

## Rejected
- Animating custom-op registration key by key: the sibling's Dispatcher walker already shows an instrumented custom op at every key (linked).
- A Triton kernel run in the browser or here: Triton has Linux wheels only (3.8.0); the Helion metal backend covers "a kernel DSL plugged in" with real runs.
- Helion autotuning curve: autotuning is timing-heavy on a shared machine and the metal backend is experimental; would not transfer to Triton on NVIDIA.
- PrivateUse1 demo device: needs a C++ runtime; little teaching value for the reader's goals.
- Compiled-vs-eager speed bars per variant: the custom kernel's slowness dominates and would mislead about registration cost; the per-call bars separate overhead from kernel instead.

## What the methodology lacked
No published figure to reproduce for most of this subject; the "reproduces" criterion became "recorded on this machine and checked by a script" (check_data.py). The FLOP count does reproduce exactly: 6 x 3,156,736 x 512.

## 2026-10-23 rebuild to the teaching contract
Built (all SVG at the measured width, inline beside the claim):
| Idea | Kind (teaching contract) | Placement | Data |
|---|---|---|---|
| Hero: one call path, six slots, the three facts highlighted | static annotated diagram (structure) | top | none (structure); key order from the sibling page |
| Custom-op slot stepper: each registration fills one slot and unlocks one more thing | stepper (process), no tweening | Reading 1.1 | custom_ops.json variants kernel_only, kernel_fake, full |
| Dynamo forward as a strip to scale by operations, inside the existing before/after | before/after animation | Reading 2.1 | graphs.json |
| Four processes, one cache | static annotated diagram (a mechanism with no visual before) | Reading 2.3 | cache_trap.json |
| What the compiler sees: custom_op, triton_op, Helion | toggle-free comparison of three structures | Reading 4 | custom_ops.json, helion.json; triton_op from source (not run) |
| Subclass tracer moved from its tab, stack drawn as SVG | stepper over recorded calls | Reading 5.1 | subclasses.json |
| Per-call and int8 forward timing bars as SVG | bars (one toggle) | Reading 3.2, 5.4 | timing.json |

Rejected at this rebuild:
- A dispatcher key walk for the custom op: the sibling page owns the dispatcher and records one call key by key (its Reading 2.2); the hero names the slots and links there.
- Keeping the Subclass tracer as a tab: it explains one mechanism (where the two intercept points sit), so it moved inline.
- A second comparison table for "choosing" (old section 8): merged into the top table; the Which extension point? tab asks the same questions one at a time.

## 2026-11-12 rollout: split layout, three 3D stages (renderer v2)
Built:
| Idea | Kind | Placement | Data |
|---|---|---|---|
| Fig. 1: one call to `ext::gelu2` down the keys as stacked glass plates (Python API, Autograd, ADInplaceOrView, Python key), then the CPU and MPS kernels, then the fake at Meta | 3D stage, 7 steps (replaces the static hero) | top, split | `mps.dispatch_lines` (the recorded `_dispatch_dump`) decides which kernels and which filled slot are drawn |
| Fig. 2: one forward as Dynamo recorded it, every operation a box, graphs as glass trays; direct call against custom op | 3D stage with a mode toggle, 6 and 5 steps (replaces the 22-frame 2D strip animation, the long-replay rule) | 2.1, split | `graphs.json` (per-graph op lists) |
| Fig. 3: the Int8Weight wrapper (shell, qdata, scale) with ATen calls arriving through `__torch_dispatch__`, the float32 temporary, the plain output, backward, flattening under compile | 3D stage, 7 steps (replaces the 2D float32 against int8 before/after) | 5.3, split | `int8` (recorded call counts, graph inputs); bytes derived from shapes |

Kept 2D (they read best flat): the custom-op slot stepper (a table filling, 3 steps, now with a step list), the cache-trap diagram, the per-call and int8 timing bars, the plug diagram (three flat structures side by side), the opcheck grid and every table. The subclass tracer stays 2D as a widget (hundreds of recorded calls: the long-replay rule, case b; no autoplay, no step list).

Rejected at this pass:
- A 3D stage for the cache trap: four processes and one directory are a flat relationship; depth would add nothing.
- A 3D opcheck grid (variants by tests as bars): pass and fail are binary; a table reads faster.
- Splitting the Custom-op lab tab: its comparison needs the full width (two variant columns side by side); its one paragraph is an introduction, not notes beside a chart.

## Lesson 21 (2026-12-24)
Built, all 2D: forward and back with every number (section 2); the parabola with the true and the claimed slope at 3 (3); 16 trainings as dots (3); the row of slots before and after the rule (4); shapes that stop at the operator (5); who finds what (6, a table: the reader looks up a row); a stepper that fills the row of `cpp::square` and shows pieces and lost slopes (7).
Not built: an animation of gradcheck moving a number (the parabola says it in one picture); a 3D stage (nothing here has depth). The three older 3D stages stay in Advanced.

Moved to lesson 22 (2026-12-24): Fig. 3 (Int8Weight), the subclass tracer, the real subclasses taken apart, the int8 timing bars. Added: the two cuts of a block as nested boxes (section 8).
