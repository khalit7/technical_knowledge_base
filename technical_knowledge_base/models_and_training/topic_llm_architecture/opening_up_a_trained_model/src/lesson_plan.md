# Lesson 12 plan: Opening up a trained model

Written 2026-12-22 before the HTML, after the runs in `lesson12/` (numbers from `lesson12/out/` through `make_l12_data.py`).

## Opening
- Where we are: lessons 0 to 11 each opened one part and ended with "What this part does once trained", each with its own test. Lesson 3 found a fact rests on a crowd of shared feed-forward units; lesson 4's relay held its late half, and its early half only for landmarks.
- The question: how do you study a whole trained model, and what do the parts do together on one fact? The guest (Qwen2.5-0.5B, its chat version) says " Paris" (0.54) after "The Eiffel Tower is located in the city of". Robin knows stories, not facts, so this lesson is on the guest; robin's smaller relative wren comes back once, for training.
- At the end: read a model's guess block by block, patch a run and read the map, choose a control and a metric and say what each can mislead about, explain superposition and what a sparse autoencoder does and does not show, and read an attribution graph knowing its limits.
- Core ideas (7): the logit lens, at every block; activation patching; the control; what the whole model does once trained (the patching map); superposition; sparse autoencoders; attribution graphs.

## Sections
1. **The logit lens, at every block: reading** (recap lesson 0). Worked: Eiffel, rank of " Paris" by block (4,993 before any block; 88 after block 21; first after 22); median over 39 facts. Slogan: reading tells you when the answer is written in the output's language, not when it is known. Wrong idea: "the model does not know until block 22". Tuned lens in one clause (lesson 0 aside, lesson 4 section 4). Ladder: readable, matters when changed, used (S5).
2. **Activation patching: changing one vector**. Names: clean run, corrupted run, patching. Worked on the toy: clean "dog bone the", corrupted "dog dog the", logit difference 7.19 against 2.19; the 2 x 3 map (row of the 2nd token: 1; last token after attention: 1; everything else 0). Then the guest: Eiffel against Colosseum (same 11 tokens), P(Paris) map. Formula: share = (m_patched - m_corrupted) / (m_clean - m_corrupted). Code: 6 lines with a forward hook.
3. **The control: is the map about this fact?** Names: control, symmetric token replacement against Gaussian noise, logit difference. Third fact (Burj Khalifa) patched in: P(Paris) 0 everywhere, but the logit difference Paris minus Rome recovers 0.2 to 0.5 at the name's tokens (Rome merely removed). Noise gives a map of the same outline that fades from the name earlier. Windows of 5 layers inflate (aside). Heads: 6 heads chosen on the other facts restore 0.97, 6 random heads 0.000.
4. **What the whole model does once trained: one fact through every part** (the map over 37 facts, by role). Read: the name's tokens carry what tells Paris from Rome from block 3 (after the first blocks glue the name's pieces, E3) to block 18; nothing in "is located in the city of"; moved: at the last token in blocks 18 to 22 by attention (6 heads); written: last token from block 22. Compare: lesson 3 removal (crowd shared across facts; removal finds what any answer of the kind needs, patching what tells one fact from another), lesson 4 relay (consistent: late half by attention; landmarks loaded early). Single feed-forward layers at the name restore almost nothing (at most 0.03); a 5-layer window 0.21 (F4 caution). Hase et al. (F3) in an aside: where patching points is not where editing works. D1 aside: wren, copying over training (3 seeds).
5. **Superposition**: by hand on the 5-in-2 toy (pentagon, bias -0.2, ReLU cuts the 0.31 and -0.81 interference). Runs: S = 0, 0.7, 0.9, 0.97, 3 seeds: 2, 4, 5, 5 features kept. Polysemantic unit (S2) in a clause: lesson 3's unit 1690.
6. **Sparse autoencoders**: top-1 SAE by hand on the toy; 5 runs on the trained toy and 5 on untrained toys; limits (S3): random baselines (Heap 2025; Korznikov 2026 0.87 against 0.90), AxBench (prompting steers better). Slogan: readable is not the same as right.
7. **Attribution graphs** (cited only, Anthropic 2025): transcoders replace feed-forward layers; Dallas to Texas to Austin; rhyme planned ahead; limits: about a quarter of prompts, ~50% next-token match on the 18-layer model, attention frozen.

## Summary, what is still open
Table of the 7 ideas. Open: everything here was measured on one 0.5B model and one kind of fact; the next lesson (13, the newest designs) changes the parts themselves. Pointers: birthday_neurons, neural_networks_already_clean.

## Advanced
A1 every map (single MLP, single attention, windows, noise) by role; A2 the fact list and pairs; A3 the toy SAE and superposition runs per seed; A4 what should move from the root's Inside lab.

## Terms
logit lens (lesson 0, re-defined s1), tuned lens (s1 clause), clean run, corrupted run, activation patching (s2), logit difference (s2), restored share (s2), control (s3), symmetric token replacement, Gaussian noise (s3), head (lesson 2 clause), subject (s4), feature, superposition, polysemantic (s5), sparse autoencoder, latent, dictionary (s6), transcoder, attribution graph, replacement model (s7).
