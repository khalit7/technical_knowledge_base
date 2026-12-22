# Lesson plan: The SVD, low rank and conditioning (lesson 9)

- **Puzzle**: the grown model's last table has 2,000 × 128 = 256,000 weights. How many can you throw away before the loss notices? Eigenvectors (lesson 8) need a square table. **Answer**: hardly any. A thin pair saves nothing above 120 directions; at 112 (7% fewer numbers) the loss is already 0.032 higher, at 64 (half) 0.270.
- **Running worlds**: the three-word W by hand (√6 and 1), then the grown model's last table. Guests: G = [(3, 0), (4, 5)] (promised by lesson 8), a pair of nearly parallel lines, three very long phrases, a stack of 20 random tables.
- **Letters**: s₁ ≥ s₂ singular values, u and v singular vectors, U Σ Vᵀ (Σ here is a table, not a sum sign: said on the spot), k directions kept, κ condition number, S stays lesson 8's WᵀW.

| # | Core idea (heading) | Worked instance | Figure |
|---|---|---|---|
| 1 | Singular values and singular vectors: which inputs does a matrix stretch most? | lengths of Wx for four inputs of length 1; S = WᵀW, 6 and 1 | stepper: input circle, output ellipse |
| 2 | Singular value decomposition: what does every matrix do? | W V = U Σ, then (0, 1) through the three factors; G | 3D stage: turn, stretch, turn on G |
| 3 | Low-rank approximation: what is lost when you keep only the strong directions? | W as a sum of two rank-1 tables; drop the second | stepper: tables added up and cut |
| 4 | Matrix norm: how big is a matrix? | √6 and √7, typical stretch √3.5 | plot: stretch against the input's angle |
| 5 | Effective rank: how many directions does the real table use? | 128 singular values, cut, loss | two plots: spectrum, loss |
| 6 | Vanishing and exploding gradients: what happens in a deep stack? | W's 1.80 stretch of a gradient; 20 random tables | log plot: gradient length per table |
| 7 | Condition number: why do some problems lose their digits? | nearly parallel lines; 5,000 cats in 32 bits | two panels: crossing lines |

Then: Build it, Summary for later, Part 3 recap with one combined problem, Interview.

**Advanced** keeps from the old page: the Eckart-Young stage, the GPT-2 truncation lab, SVD against eigendecomposition, LoRA adapters measured, pseudo-inverse, four subspaces, nuclear norm, polynomial run in 32 bits, the error bound, preconditioning and Muon, GaLore, MLA, PiSSA, embeddings and attention facts, which tool when. New: longest-output proof, the two proofs of the best cut, other ways to cut W₂.

**Example questions of the course plan and where they are answered**: in `README.md`.
