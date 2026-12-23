# Animation and visual types that worked

The catalogue of visual types that earned their place on built pages: what each is, when to reach for it, what makes it good, and a folder in this repo to read before building one. Paths are relative to `technical_knowledge_base/`. Pick by the content ([choosing.md](choosing.md)); build with [mechanics.md](mechanics.md).

Most pages need two or three of these, not ten. Every type below still has to pass the same test: it teaches something a sentence or a static figure cannot. Choose the kind first with the decision rule in [../teaching/teaching-contract.md](../teaching/teaching-contract.md): a static annotated diagram or a stepper is often the better choice, and is listed as types 14 and 15 below.

---

## 1. Before/after on the same input (the most important type)

**What it is.** One input (a token, an image, a batch, a training step, a request, a session) run step by step through the method that was replaced and through the method that replaced it, with a toggle between the two, drawn to the same scale, so the difference is seen rather than described.

**When to use it.** Whenever a page explains a mechanism that replaced an earlier one, or a process that unfolds in steps. Khalid asks for it by name; root pages carry at least one per axis where a mechanism replaced another, and each lab tab at least one where it fits.

**Anatomy of the reference (the MLA explainer, Khalid's favourite).** Fig. 4 of Attention variants: `models_and_training/topic_llm_architecture/attention_variants/src/parts/44_js_sc_mla.js`, in the Reading tab's MLA section.
- **One input, two methods.** One token through one attention layer under MLA (compress to a 512-number latent, add the 64-number decoupled RoPE key, cache 576 numbers, rebuild heads in prefill, absorb in decode), and a toggle that runs the same token through standard multi-head attention.
- **Drawn to scale.** One square is 64 numbers, so 576 against 32,768 numbers cached per token per layer is visible as area, not just stated. The scale is printed on the card.
- **An explanation for every step** (now a step-list item on the left, in HTML): what happens and why it matters, with the formula and the number at that step. Seven steps for MLA, six for standard attention, each mode with its own step list.
- **Running counters** that tie the picture to the numbers the text quotes (numbers cached, bytes per token over 61 layers, read per decoded token).
- **Controls:** play and pause, step back and forward, a scrubber over the steps, and a speed control (0.5x, 1x, 2x), so a reader can stop on the step they are thinking about.
- **Good manners:** the motion rules in [mechanics.md](mechanics.md) (Motion manners).

**What makes it good.** The static switch shows two end states; the animation shows how one becomes the other. The earlier rejection of this animation as duplicating the static mode switch was wrong, and the log says so.

**Other examples to read.**
- `models_and_training/topic_generative_and_multimodal/src/parts/26_js_sc_fam.js` (Fig. 1 of the generative root): one real Fashion-MNIST image made by five families of generator, one lane each, every frame exact arithmetic on the real image and one seeded noise draw.
- `models_and_training/topic_generative_and_multimodal/flow_matching/src/parts/26_js_sc6rf.js` (Fig. 6): the same noise under 1-RF and 2-RF, one Euler step of each.
- `systems_and_performance/topic_ml_infra_and_orchestration/storage_and_data_movement/src/parts/27_js_sd_io_async.js`: the same 60 training steps with no checkpoints, synchronous and asynchronous checkpoints, from measured step times (a long replay, so a widget that never autoplays).
- `models_and_training/topic_llm_landscape/anthropic_claude_family/src/parts/12_js_sim.js`: the same 16-turn agent session with and without prompt caching, one square per 1,000 tokens, cost counters.
- `systems_and_performance/topic_ml_infra_and_orchestration/fault_tolerance_at_scale/src/parts/32_js_ft_rec.js`: one failure under two recovery designs on one clock.
- Shared controller to reuse: `RD.anim` in [../build/templates/21_js_rd_common.js](../build/templates/21_js_rd_common.js).

---

## 2. Stepped mechanism with captions and counters

**What it is.** One input through one pipeline, stage by stage, without a competing method: the same controls, captions and counters as type 1.

**When to use it.** A process with a clear order whose intermediate states matter (encode, quantise, decode; patchify, project, merge into the language model; gather, compute, reduce-scatter). If there is an earlier method, make it type 1 instead.

**What makes it good.** Real intermediate values (real vectors, real token counts, real shapes) instead of decorative ones; a step-list item per stage with the shape and the number; counters that end on a number the text quotes.

**Reference folders.**
- `models_and_training/topic_generative_and_multimodal/autoencoders_and_vaes/src/parts/28_js_sc1hero.js` (Fig. 1): one test image through the ConvAE hourglass, the three bottlenecks from its recorded codes, the recorded reconstructions.
- `models_and_training/topic_generative_and_multimodal/src/parts/35_js_vl_2pipe.js`: one image through SmolVLM-500M with real vectors, or LLaVA-1.5 with config-derived shapes (colours labelled illustrative).
- `whats_new/papers/zero/src/parts/14_js_step.js`: one 8-layer training step on 2, 4 or 8 GPUs, two ZeRO stages at once, memory strips to scale (2 : 2 : 12 bytes), arrows for all-gather and reduce-scatter, counters against 2 or 3 times the parameter count.

---

## 3. Toggle-compare of end states

**What it is.** A segmented switch that redraws the same diagram under two or more designs, without stepping (two encoders on the same image, prefill against decode, per-layer against whole-model accounting).

**When to use it.** The difference is in the result, not in the order of operations, or a stepped version would repeat type 1 already on the page.

**What makes it good.** Same input, same scale, same layout, so only what differs moves. Counters or a short table under the drawing name the difference in numbers.

**Reference folders.**
- `models_and_training/topic_generative_and_multimodal/vision_encoders/src/parts/27_js_sc2patch.js` (Fig. 2): one image as patches, tokens and readouts, with a patch-size switch (32, 16, 14).

---

## 4. Parameter slider over recorded runs

**What it is.** A slider or segmented control whose positions are real recorded runs (guidance scale, sampler steps, batch size, rank), each position showing that run's samples and metrics.

**When to use it.** The quantity cannot be computed in the browser (it needs a model) but a handful of cheap local runs span the interesting range.

**What makes it good.** Every position is a run that happened, with its numbers from the run's log; the default lands on the setting the text discusses; the axis covers the failure end too (over-guidance saturating pixels, one step too few).

**Reference folders.**
- `models_and_training/topic_generative_and_multimodal/diffusion_from_zero/src/parts/27_js_dz_guide.js` (section 6): the guidance cards over the tiny model's recorded runs and the SD 1.5 sets.
- `models_and_training/topic_generative_and_multimodal/diffusion_from_zero/` (Sampler workbench tab): sampler and step count over recorded runs of the tiny model.

---

## 5. Scrubbable timeline or Gantt chart

**What it is.** Resources (GPUs, nodes, ranks, rollout slots) on one axis, time on the other, bars for jobs or phases; a scrubber or play button moves a time cursor, and policies are compared on the same workload.

**When to use it.** Scheduling, pipelines, overlap of compute and communication, stragglers, synchronous against asynchronous work: anything where the question is "who waits, and for how long".

**What makes it good.** The bars come from a real run or from a simulator checked against one (the Scheduling lab's JS simulator is a line-by-line port of its Python one, compared by a script); idle time is visible as empty area; a makespan or utilisation counter under the chart.

**Reference folders.**
- `systems_and_performance/topic_ml_infra_and_orchestration/src/parts/31_js_sc_3w1.js` and `31_js_sc_4w23.js` (Scheduling lab): the same eight-job queue on real Slurm under FIFO and backfill, then fairshare and preemption.
- `systems_and_performance/topic_ml_infra_and_orchestration/fault_tolerance_at_scale/src/parts/33_js_ft_str.js`: straggler Gantt, compute against wait per rank per step, from measured runs.
- `models_and_training/topic_llm_landscape/deepseek/src/parts/20_js_pipe.js`: pipeline schedules (1F1B, ZB1P, DualPipe) as a rank by time grid.

---

## 6. Particle and flow fields

**What it is.** Many points (a few hundred) moved by a real field on a 2-D toy: noise flowing onto a data distribution, gradient descent trajectories, a density being transported.

**When to use it.** Generative transport (flow matching, diffusion ODEs), optimisation on a surface, anything whose idea is "where does each point go".

**What makes it good.** The field is the trained network itself, run live in the page (small MLPs shipped as int8 weights with per-row scales), so solver choice and step count change the result honestly; a straight-path against curved-path toggle shows reflow; a step count control shows discretisation error. `requestAnimationFrame` only while visible.

**Reference folders.**
- `models_and_training/topic_generative_and_multimodal/flow_matching/src/parts/24_js_fm_field.js`: noise points flowing onto a ring of 8 Gaussians under the exact field or the trained networks (int8 weights from the root's `src/flow/toy2d.py` and the page's `src/runs/fm_toy.py`).
- `models_and_training/topic_generative_and_multimodal/flow_matching/` (2-D flow playground tab): two panels on the same noise, exact fields, ODE against SDE, reflow rounds.

---

## 7. Token, patch and attention maps

**What it is.** An image or a text shown as the units a model actually sees (patches, tiles, VQ codes, tokens), with what each unit becomes and what attends to what.

**When to use it.** Whenever "how many tokens" or "what the model saw" drives cost or failure: vision encoders, VLM tiling, image tokenizers, cross-attention, positional encodings.

**What makes it good.** The units come from the real processor or tokenizer (counts checked against it), the grid is drawn at the true resolution and patch size, and hovering or tapping a unit shows its index and its numbers. Attention maps are real weights from a small model, never painted.

**Reference folders.**
- `models_and_training/topic_generative_and_multimodal/vision_language_models/` (What the model saw tab): tiles and token positions from SmolVLM's real processor.
- `models_and_training/topic_generative_and_multimodal/latent_diffusion_and_dits/` (Cross-attention viewer tab): precomputed SD 1.5 cross-attention maps for a prompt.
- `whats_new/papers/attention_is_all_you_need_transformer/src/parts/`: every attention map (encoder, masked decoder, cross) of a live toy Transformer.

---

## 8. Calculator whose presets show their residual

**What it is.** A formula made interactive (memory, FLOPs, tokens, cost, goodput) with presets for real models or published runs; each preset shows the computed value, the published value and the residual between them.

**When to use it.** The page quotes a number that follows from a formula and a configuration. Recompute it, let the reader move one parameter, and show where it lands against the published figure.

**What makes it good.** Defaults reproduce a published figure, and the card says whether independently or by construction. A residual is a fact about the accounting, not an error to tune away: the explanation says where each one comes from, and no input is fudged to hide a gap. Inputs come from configs and papers, never from images.

**Reference folders.**
- `models_and_training/topic_llm_training_and_post_training/src/parts/34_tab_scale.html` and `34_js_scale2_calc.js` (Scaling calculator): residual over published per preset, the lab's own MFU or a stated 40%.
- `models_and_training/topic_generative_and_multimodal/src/parts/35_js_vl_3budget.js`: SmolVLM's processor arithmetic, checked against the real processor.
- `systems_and_performance/topic_hardware/power_cooling_and_reliability/src/parts/28_js_pw_ckpt.js` (section 6, with the model in `23_js_pw_engine.js`): exact expected efficiency against the checkpoint interval with Young and Daly marked and a seeded simulation check.
- `models_and_training/topic_llm_architecture/long_context/src/parts/34_js_kc_2ui.js` (KV-cache calculator tab, core `19_js_kc_1core.js`): KV memory for any config, the same arithmetic as the topic's `calc.py`.

---

## 9. Explorers and inspectors

**What it is.** A filterable table, a pick-two diff, a similarity matrix or a picker over many real items (configs, models, embeddings), with a detail panel that opens each item's source.

**When to use it.** The question is "across all of X, how does Y vary" or "which one for my job": model maps, config diffs, licence checkers, metric choosers.

**What makes it good.** Every cell sourced and dated, filters that change the picture, a sensible starting selection, and derived columns computed from the data with their formula. Categorical facts are read verbatim, never paraphrased into thresholds.

**Reference folders.**
- `models_and_training/topic_llm_landscape/deepseek/src/parts/24_js_cfg.js`: nine models' configs side by side with derived KV per token.
- `models_and_training/topic_generative_and_multimodal/src/parts/36_js_mm_4pick.js` (Model map): which model for which job, filtered by licence need and a weights-only memory estimate.

---

## 10. Predict, then reveal

**What it is.** A question with choices before the answer: the reader commits, then sees the real result (a measured run, a table, a live demo) and why.

**When to use it.** Where a common belief is wrong or the answer is surprising: the costliest ablation, what breaks without positions, whether most failures are hardware. Teaching pages from zero use several per tab.

**What makes it good.** The reveal is real evidence, not a paragraph; wrong answers get a sentence on why they are tempting; the drill sits right after the text that equips the reader to answer.

**Reference folders.**
- `models_and_training/topic_generative_and_multimodal/src/parts/23_js_rd_drills.js`: the Reading tab's predict-then-reveal drills, numbers filled from the lab data.
- `whats_new/papers/attention_is_all_you_need_transformer/src/parts/11_js_ui.js` (the predict widget) and `13_js_read.js`: three questions before the answers, with live demos.

---

## 11. Drawn-to-scale diagrams

**What it is.** A static or lightly interactive diagram whose areas or lengths are proportional to the quantities (cells per expert, bytes per parameter, layers by type, cache per layer).

**When to use it.** Any comparison of sizes that prose states as a ratio: 8 of 128 experts lit against 10 plus 1 of 512; 2 : 2 : 12 bytes per parameter; 576 against 32,768 numbers.

**What makes it good.** The unit is printed (one square is 64 numbers), both sides share it, and log scales are never used for areas. Layer strips show every layer of the real config.

**Reference folders.**
- `models_and_training/topic_llm_landscape/alibaba_qwen/src/parts/11_js_moe.js`: expert grid, Qwen3 against Qwen3-Next, to scale.
- `models_and_training/topic_llm_architecture/attention_variants/src/parts/44_js_sc_mla.js`: the cached arrays inside the MLA explainer, one cell = 64 numbers.
- `models_and_training/topic_llm_architecture/llm_architecture_gallery/src/parts/`: layer strips and the attention ladder (one token through MHA, GQA, MQA, MLA, sliding window, Gated DeltaNet, KDA with MHA dashed behind each).

---

## 12. Live toy model in the page

**What it is.** A real model small enough to run in plain JS (tens of thousands of parameters), trained offline exactly as the source describes, with its forward pass checked against PyTorch.

**When to use it.** Architecture papers and mechanisms where seeing real outputs and real internals beats any illustration; ablations trained the same way show what a component does.

**What makes it good.** Held-out accuracy reported with how the test set was drawn; JS against PyTorch agreement stated; ablations that do not reproduce the paper's effect at toy scale say so beside the paper's figure.

**Reference folders.** `whats_new/papers/attention_is_all_you_need_transformer/` (35,184-parameter Transformer, logits within 1.1e-5 of PyTorch); `models_and_training/topic_generative_and_multimodal/flow_matching/src/parts/24_js_fm_field.js` (live flow networks).

---

## 13. One axis for the whole subject (timelines, lineage, sweeps)

**What it is.** Every item of the subject on one axis, usually time: releases by lab, model families by lane, a year sweep that fills quarter by quarter.

**When to use it.** "How did we get here" and "who did it first" questions, and for a root's map of the field.

**What makes it good.** Every mark is a sourced, dated row; filters by kind; a year sweep or time-lapse with counters when the order matters; caveats on any derived "first".

**Reference folders.** `models_and_training/topic_generative_and_multimodal/src/parts/36_js_mm_2time.js` (Model map timeline with a year sweep); `models_and_training/topic_llm_landscape/src/parts/30_js_time_c_tl.js` (release timeline by lab).

---

## 14. Static annotated diagram

**What it is.** One drawing of a structure (a decoder block, a memory hierarchy, the parties in a protocol, a cluster's layout) with every label on the figure and a one-line title saying what to notice. No motion, no controls.

**When to use it.** Whenever the content is a structure, not a change: who talks to whom, what contains what, where data sits. It is the cheapest visual and often the best one; the 2026-10-23 audit found pages such as MCP explaining host, client and server in a 9,000-word Reading tab with no diagram at all.

**What makes it good.** Drawn at the measured width, labels at least 11 px, one highlight colour for the part the section is about, the explaining sentence right beside it. A hero figure is usually this type.

## 15. Stepper (a static sequence the reader advances)

**What it is.** A process shown as numbered frames: Next and Back buttons (and arrow keys), one caption per frame, the changed part highlighted in each frame. Unlike type 1 there is no tweening: each frame is a still. Built with `RD.anim` it plays its frames by itself once in view like any animation (Khalid, 2026-11-06), and its frames are written out as the `ol.sx` step list on the left.

**When to use it.** A process whose steps matter more than the motion between them: a handshake, an OAuth flow, a request through a serving stack, a training step through a parallelism scheme. Evidence: a fair sequence of stills does about as well as animation, and learner-paced segments help most (Tversky et al. 2002; Rey et al. 2019).

**What makes it good.** Same layout in every frame so only the change moves; the caption says what changed and why; the frame count is shown ("step 3 of 8"). `RD.anim` with tweening off does this.

**Long replays.** **More than about 12 frames: an episode walked state by state, hundreds of pulls or episodes) are never one step per frame** (2026-11-06). Either (a) the motion is the point: group it into at most about 8 explained stretches, one `ol.sx` item per stretch, each stretch playing its frames during its step, with the normal autoplay rules (the four-learner stage on Model-free prediction and control); or (b) the outcome of a run the reader drives is the point (seeds, a learning rate, a 500-episode curve): it is a widget, with no autoplay and no step list, opening on an informative frame and explained by the paragraph on its left. A live per-frame caption may sit under either, but is never the only explanation.

**For an algorithm's loop: the data table that fills.** The loop's stages as a strip on top, and under it the method's own data as a table, one row per item, whose columns fill in as the steps go, grouped by when they are computed (stored while playing, computed once, recomputed every step). Every number is real, from a script whose code is the code shown on the page. Built for PPO on the policy gradients page (`src/parts/42_js_l5_ppo.js`, `src/ppo_walk.py`, 2026-12-23); a flowchart of the stages alone was rejected, because it names them without showing what is stored or computed.

## 16. Real image

**What it is.** A photo or a source's own figure: a GPU die, an HBM stack, a rack, a paper's architecture figure that people cite, a real dashboard or log.

**When to use it.** When the reality itself teaches (what a node actually looks like, the figure every paper references) and a drawing would be a weaker copy. Never for a mechanism a drawing explains better, and never an AI-generated image of a mechanism.

**What makes it good.** Small WebP in the page's `img/` folder, alt text saying what it shows, the source and licence named under it ([../teaching/teaching-contract.md](../teaching/teaching-contract.md) Images).

## 17. 3D stage (stacks, shapes, many matrices, spatial systems)
**Reference:** the Attention Is All You Need paper page, every section of The paper tab (2026-11-06).
**When to use it.** When the concept has real spatial structure or depth separates what a flat drawing overlaps: the model's two stacks, a vector splitting into heads, an FFN's expansion, attention weights of four heads as bar fields, a causal mask as walls. Only when it passes the 2D-by-default test in [../teaching/teaching-contract.md](../teaching/teaching-contract.md).
**What makes it good.** A step list on the left explains each step; real numbers from the page's toy model or recomputation; a few large objects per step (the camera glides in close when a step is about one item); glass plates for matrices and flowing dots where data moves; upright labels; drag to turn. Reference: Fig. 3 on that page. How to build: [three-d.md](three-d.md).

## Patterns that were rejected (do not rebuild)
- Endless loops and idle motion (a model spinning, a pulse that never stops): autoplay plays the explained steps once and stops; the reader can always stop on a step. The one exception is a flow (dots streaming along the path data takes in a 3D stage), which shows something real moving.
- The same concept drawn again on a second page (link the owner's visual).
- A visual of a single number with nothing to move.
- Data that exists only as figure images (read printed labels or decode vector figures; never read curves by eye).
- Stacked bars on a log axis (the later, smaller stages vanish or the bar lies about sums).
- Pies or sankeys across sources whose categories are not comparable.
- Dated scatters whose labels collide at phone width when a count chart says the same.
- Price-history, business-ledger, training-bill and compute-across-generations tabs, unless the page truly centres on them (Khalid removed them from DeepSeek).
- Step-by-step drawings of an escape or attack route (the text and dated checks carry it).
- A toy tuned until it agrees with the paper: show the honest toy result instead.
