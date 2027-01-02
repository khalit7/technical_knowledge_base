# Lesson 5 plan: Activation patching and causal tracing: which vectors are enough for the answer, and which are needed?

Written before the HTML (2027-01-01, it-l5). Numbers come from `l5/out/*.json` (runs in `src/l5/`); none are written before their run.

## Opening
- Where we are: lesson 0 copied the whole name's vectors from Wade Vesrow's run into Madge Taffiss's run and got Wimden back up to block 3; at " of" only late. Lesson 4 read the guess after each block without changing anything.
- The question on magpie: which single (block, position) vectors are enough to bring Wimden back, which are needed for it, does the answer depend on how we corrupt and what we measure, and (lesson 0's open question) do the name's vectors after block 3 hold the town, or only who the person is?
- At the end: run a patching map both ways, read it with its controls, choose corruption and metric knowingly, and test one path.
- Names: magpie, the guest, Wade Vesrow, Madge Taffiss, Wimden, Pluffden are names; b (block), t (position), M (a metric), P, LD are variables.

## Core ideas (7), section headings
1. Clean and corrupted runs: two prompts of the same length, differing in the fact; the measure (whole-town log-probabilities), logit difference LD, restored share.
2. Denoising: clean into corrupted; "is this vector enough?"; the patching map over (block, position); page pair then mean over pairs, 3 seeds; by-construction cells (the start token, " of" after block 6 up to the first piece); controls: untrained magpie (share undefined, nothing to restore).
3. Noising: corrupted into clean; "is this vector needed?"; the map; where the two disagree (single name pieces: enough-ish in denoising, hardly needed in noising; whole name both).
4. (plain) Why enough and needed disagree: AND and OR. Three units by hand; then the wired model (mechanism first), per-head table, denoising and noising: what each finds.
5. Causal tracing: Gaussian noise on the name's embeddings (Meng), against another name (symmetric token replacement). Map; single positions restore nothing under noise; attention and feed-forward outputs (window 1 and 3).
6. The metric: probability against logit difference; wired model shows both failure modes (LD credits removing the wrong answer: head 0.0 denoise LD 0.50 vs P 0.08; P hides the backup 1.1); magpie maps under both; Zhang and Nanda recommend LD, architecture lesson 12 led with P: show both.
7. Path patching: the name's vectors after block 3 with later feed-forward layers held at their corrupted values; does the town still come back? Town or identity; what lesson 12 adds (the graph through transcoders).

## Advanced
A1 per-seed maps and values; A2 window sizes; A3 second pair draw; A4 zero, mean and resample ablation compared (Heimersheim and Nanda's table); A5 the OR-gate typo in the source; A6 Hase et al. (localisation against editing); A7 subspace patching illusion and DAS; A8 the probe test of town against identity; A9 KL as a metric; A10 not run here: Zhang and Nanda's PAIRED FACTS on GPT-2 XL.

## Terms (where defined)
clean run, corrupted run, symmetric token replacement (s1); whole-town log-probability, logit difference, restored share (s1); denoising, enough (sufficient), patching map (s2); noising, needed (necessary), lost share (s3); AND, OR (s4); Gaussian noise, causal tracing, off distribution, attention output, feed-forward output, window (s5); probability metric, negative component (s6); path, path patching (s7).
