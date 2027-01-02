# Lesson 9 plan: Reverse engineering modular addition: what does a complete explanation of a model look like?

Page prefix `it9`. Model: the world's modular-addition model (`src/world/modadd.py`, Nanda et al.'s mainline), 5 seeds plus
two variants of seed 0 (no weight decay; half the pairs). Every number from `src/l9/out/*.json` (scripts in `src/l9/`).

## Opening
- Where we are: lessons 0 to 8 opened magpie a piece at a time; lesson 8 named a circuit and tested what else can be deleted. No
  explanation of magpie is complete: each found a place or a few parts, never the whole computation.
- The question: what does a complete explanation look like? Take a model small enough to finish: one layer, trained on
  (a + b) mod 113. The puzzle: it fits its training pairs by step 150, and for thousands of steps gets the held-out pairs right
  no more often than chance; then, between steps 5,930 and 9,040 (by seed), it gets them all right. What algorithm does it run,
  and why the wait?
- Names and variables: a, b, c are numbers 0..112 (variables); k a frequency; w = 2 pi k / 113. "The model" / "seed 0" are names.
- Core ideas (7): grokking; Fourier features; key frequencies; the Fourier multiplication algorithm; restricted and excluded
  loss; progress measures and the three phases; weight decay as the pressure.

## Sections
1. Grokking: test accuracy jumps long after training accuracy is perfect. Curves, 5 seeds, log axis. Memorisation defined.
   Control: chance = 1/113. Check: predict what happens with half the pairs (850) or no weight decay (never).
2. Fourier features: is the embedding secretly made of waves? Aside: a Fourier transform in one screen. Spectrum of seed 0's
   embedding: 6 frequencies carry most of its norm; untrained control flat; no-weight-decay flat.
3. Key frequencies: which waves does the output use? W_L spectrum; 4 or 5 per seed, different per seed (table); the 5% rule.
4. The Fourier multiplication algorithm: addition as rotation. Worked: a = 80, b = 50 (a held-out pair), k = 25. Clock
   picture (measured angles), the identity, cos(w(a+b-c)) peaks at 17, one frequency nearly ties (8, 26), the sum of 4 does not.
   Logits fit by the sum of cosines (share of variance, all seeds; untrained control). Where in the network: aside (neurons).
5. Restricted and excluded loss: delete everything the explanation does not name. The one results table: 5 seeds, test loss,
   restricted, excluded, random-frequency control, MLP kept along 2K directions or outside them.
6. Progress measures and the three phases: restricted and excluded loss through training; phases located per seed;
   excluded loss rises before test accuracy jumps.
7. Weight decay as the pressure: no weight decay never groks; weight norm falls in circuit formation and cleanup; half the
   pairs groks at 850. Why weight decay favours the circuit (aside, likely not proved).
- At scale box (section 4): Kantamneni and Tegmark 2025 (GPT-J, Pythia-6.9B, Llama3.1-8B; helix; periods 2, 5, 10, 100);
  Zhou et al. 2024 (Fourier features in pre-trained LLM addition).
- Summary for later; what is still open (lesson 10: rewriting a big model in readable parts).

## Advanced
A1 Clock or pizza (Zhong et al.) with our a - b check. A2 Power et al.'s data-fraction curve and our 50% run. A3 Neurons as
wave polynomials (our share vs Nanda's 84.6%). A4 Every per-seed number. A5 Ours against Nanda et al. A6 How restricted and
excluded loss are computed exactly. A7 Why these key frequencies (the same start picks 5 and 25).
