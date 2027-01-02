# Lesson 0 plan: Start here: can we read what a model computes?

Page: `topic_interpretability` (the topic root), title "Topic: interpretability". Prefix `it` (ids `it-...`, storage key `it-tab`). Written 2027-01-01 by it-l0 from `course_plan.md` section 0, before any run on magpie. Every sentence that depends on a magpie number waits for its run (`src/lesson0/`), and every such number reaches the page through `lesson0/out/prose.json` (`@@key@@` in the parts).

## The opening
- **Where we are.** Architecture lesson 12 ("Opening up a trained model") followed one fact through the guest (Qwen2.5-0.5B-Instruct): read it (the logit lens), change it (activation patching), compare with a control. It could not check its answers: nobody knows what the guest learned, or from which sentences.
- **The problem, on magpie.** magpie, the course's own 17M-weight GPT, was trained on stories plus text about an invented world whose every fact we wrote. Give it "<person> lives in the town of" and it answers "<town>". Where inside magpie is the town decided: at the person's name, at the last word, in which block? Guess first, then measure.
- **At the end** you can hook a model's vectors, read them two ways (attention, lens), change one and rerun, run the control that says what the change means, and say why this course trains its own model on an invented world.
- **This lesson's 5 core ideas:** 1 Interpretability, 2 Known answers, 3 Activations, 4 Intervention (activation patching), 5 The control.
- **You need** architecture lesson 12 (and through it lessons 2 to 4: attention, the feed-forward layer, the residual stream).

## Sections
### 1 Interpretability: what does it mean to explain a model?
- Definition box: interpretability is finding out how a trained network computes its outputs from its internal vectors and weights, and checking that the explanation is true.
- The worked instance: the prompt and magpie's answer (with P of the town, 3 seeds). Three ways to "explain" it: the behaviour ("it answers the town it was told"), the place ("the town is held at the name's last token"), the parts ("these heads move it"). Lesson 1 owns the distinction; here one line each.
- The course's one question, said once and kept: how do you know an explanation is true?
- Contrast with evaluation: an eval measures what the model does (which prompts it gets right); interpretability asks how. Link the evaluation course.
- Visual: magpie as a stack (static diagram): tokens, embeddings, 6 blocks (attention then feed-forward, each adding to the stream), final norm, output layer; the read points marked (after each block, at each token) and the patch point. Numbers on it: 6 blocks, width 384, 6 heads, 9,216 feed-forward units, 8,192 tokens, 17M weights.
- Recap. Next: to check an explanation we need a model whose right answers we know.

### 2 Known answers: a world we wrote, so explanations can be checked
- Definition box: a known answer is a fact about the model's task that we know independently of the model: the right output, which training sentences held it and how often, what intermediate facts it needs.
- Worked: the fact table (people → towns → countries), three people shown with their town, country, rung; the frequency ladder (each person's facts seen 1, 10, 100, 300 or 1,000 times (the world was retrained with this ladder after v0, 1 to 100, learned almost nothing)); held-out wording; two hops (in one line; lessons 2, 4, 12).
- What known answers do and do not give: they give the right output and its exposure, not magpie's mechanism. A method's claim is checked against what must be true (a country probe must fail on untrained magpie; a patch at a position the name never reaches cannot matter).
- Measured: magpie's accuracy on its home-town facts by rung, 3 seeds (table, one row per rung, one column per seed). Is a fact seen once known?
- Aside "Why an invented world?": real facts are confounded with frequency, wording and related facts; nobody knows what the guest saw.
- Visual: the fact table diagram (people → towns → countries) with the ladder rungs coloured.
- Check (skippable): predict accuracy on rung 1 before the reveal.

### 3 Activations: reading what a run produces
- Definition box: activations are the vectors a forward pass computes at each block and token; reading them with a hook (a function PyTorch calls with a layer's output) changes nothing.
- Worked: the prompt's tokens (with the name in pieces); the stream after each block is 384 numbers per token; 7 readings × T tokens.
- Two readings, both first looks: (a) attention weights at the last token (where does the last token look, block by block); (b) the logit lens (what the stream would say if magpie stopped after block b; lesson 4 owns it) at the last token: the town's rank after each block.
- The guess check (click to reveal): from the attention map, which position holds the town? Then "reading says where the last token looks and when the town is readable; it does not say which vectors the answer needs".
- Code aside: the hook in 6 lines (run as printed).
- Visual: one figure with a toggle: attention from the last token (blocks × positions heatmap, mean over heads) | lens rank after each block.

### 4 Intervention: activation patching on magpie
- Definition box: an intervention changes an activation during a run and measures the output; activation patching copies one vector from a run on one prompt (clean) into a run on another (corrupted).
- Worked: clean = person 1 (town 1), corrupted = person 2 (town 2), names of the same token count; copy the stream after block b at (name's last token) from clean into corrupted; P(town 1) before, after; restored share = (P_patched − P_corrupted) / (P_clean − P_corrupted). Then the same at the last token.
- Measured: the share per block at the name's last token and at the last token, the one pair (seed 0) and the mean over all pairs, 3 seeds.
- Visual: before/after stepper on the same prompt (clean run, corrupted run, patched run, output bars), then the share curves.
- The tempting wrong idea: a share of 1 at the last token after block 6 is a finding (it is by construction: that vector is the whole input of the output layer).

### 5 The control: the same measurement where the effect should not appear
- Definition box: a control is the same measurement run where the effect must not appear, so a result can be told from an artefact of the method.
- Three controls: (a) a donor from the recipient's own town (nothing should change); (b) untrained magpie (step 0): nothing to restore; (c) by construction: last token after the last block restores 1 in any model.
- Measured: (a) the share and the recipient's own town probability, 3 seeds; (b) P(town) clean against corrupted on untrained magpie.
- Visual: bars per block: real donor, same-town donor, untrained.

### The answer
- The guess (attention) against the measurement (patching): table, 3 seeds.
- Slogan: "Look, then change it, then compare with a control."

### The course
- The 16 lessons after this one, in order, one line each (the question), titles from the course plan, plain text with "Being built" until each is published. The last page read last.
- How to read it: every lesson opens on magpie, runs one method whole, checks it against known answers and a control; asides and Advanced can be skipped.
- What it assumes and adds: architecture lesson 12 is the one-fact overview; this course gives each method its own lesson, its failure modes and its check.
- Where it stops: evaluation owns judges and statistics (eval_statistics for seed spreads); the two article pages.

### Summary for later
The five core ideas, one line each with the measured number; "you can now"; what is still broken (attention looked one way, patching said another: which of these is an explanation? Lesson 1).

## Advanced
- A1 magpie's training curves per seed (from the world's logs).
- A2 accuracy per rung and per template (trained against held-out wording), 3 seeds.
- A3 the full patching map (every position × block), seed 0, and per rung.
- A4 the lens over all people by rung: the block where the town first becomes top-1.
- A5 how the guest compares (architecture lesson 12's numbers quoted, not re-run).

## Terms and symbols (where shown, named, defined)
magpie (section "Start"), untrained magpie (5), the guest (Start), block, residual stream, attention, head, feed-forward layer (1, re-defined in a clause), token, logit, probability P, rank (3), hook (3), activation (3), logit lens (3), clean run, corrupted run, patch, restored share (4), control (5), rung, frequency ladder, fact table, held-out wording, two hops (2), seed and seed spread (2 or 4). Names: magpie, the guest, people and towns of the invented world are names; b (block), P, T are variables.
