# Figure ideas: Entropy, cross-entropy and KL (lesson 14)

Question of the lesson: which part of a loss could a better model remove? Colours: green the truth, blue the model, orange the mistake.

| Section | Idea | Status |
|---|---|---|
| 1 | Halvings against probability: 1, 1/2, 1/4, then the model's 0.090 | built, stepper `su` |
| 2 | Two question trees, 1.5 against 1.75 questions | built, stepper `en` |
| 2 | Entropy against the share of sat, highest at the even choice | built, still `hsf` |
| 3 | Blocks: width how often, height how surprised, area the cross-entropy | built, stepper `ce` |
| 4 | The loss as floor plus mistake, word by word, then through training | built, stepper `kl` |
| 4 | ln x under x - 1 (in the proof aside) | built, `lnf` |
| 5 | One bell for two hills, both directions | built, stepper `di` |
| 6 | Perplexity of four guessers, log axis | built, still `ppf` |
| 7 | One model, two rulers: per token and per byte | built, still `bbf` |
| 8 | Compressors and models above an unknown floor | built, still `flf` |
| 5 | A 3D surface of KL over mean and spread | rejected: the two bells show it directly |
| 8 | Photo of Shannon's guessing game | rejected: shows nothing the words do not |

# The Advanced tab's figures (the earlier page)

Updated 2026-10-24 (rebuild to the teaching contract): section numbers below are the old ones; the Reading tab is now sections 1 to 12. IT13 and IT14 added; IT7 moved from old section 4 to section 11 (its point is the estimator collapse).

Central question: what does a log-loss number mean, and which part of it can a model remove?

| # | Idea | Score /16 | Data and formulas | Placement | Status |
|---|---|---|---|---|---|
| IT1 | One stream, two codes: 16 symbols from p encoded with p's code and q's code, bits to scale, counters converge to H(p) = 1.75, H(p,q) = 2.375, KL = 0.625 exactly (dyadic) | 15 | MacKay eq. 5.23; recompute.py | Reading s6 (before/after animation) | built |
| IT2 | Huffman build on the root's tiny bet, 5 steps; L 1.335 vs H 1.201; blocks 1.2145, 1.2107, 1.2094 | 12 | MacKay Thm 5.1 | Reading s3 | built |
| IT3 | Forward against reverse KL: one Gaussian fitted to two humps by gradient descent, both runs stacked, valley mass and both KLs as counters | 15 | grid integration; moment matching derived | Reading s7 | built |
| IT4 | InfoNCE estimate against N for five correlations, optimal critic, true I and ln N lines | 14 | CPC, Poole eq. 10, McAllester-Stratos | Reading s9 | moved to lesson 15 (2026-12-22) |
| IT5 | Arithmetic coding of "sat cat cat": nested intervals, width = product of probabilities, bits = total surprise | 12 | MacKay §6.2 | Reading s11 | built |
| IT6 | Compression ladder: raw, order-0 Huffman, five compressors, four models on 10 KB of Darwin | 14 | measured | Reading s11 | built |
| IT7 | Plug-in conditional entropy F_N on book and passage against model BPB (estimator collapse) | 13 | measured; Shannon 1951 | Reading s4 (and s14 text) | built |
| IT8 | Plug-in entropy bias against N with Miller-Madow and the formula; plug-in MI of independent variables | 12 | Paninski eq. 4.6 | Reading s14 | entropy half built; the mutual-information table moved to lesson 15 (2026-12-22) |
| IT9 | Entropy and KL lab: two editable distributions, all divergences, KL terms per outcome, Huffman codes for both | 14 | IT core | own tab | built |
| IT10 | Real text tab: 4 models x 3 texts (tokens, PPL, BPB, BPC, whitespace tokens), PPL vs BPB ranks, first 40 tokens, prefix chart against compressors | 15 | score.py, comp.py | own tab | built |
| IT11 | Same model, four perplexities (token, word, token pair, byte) | 13 | exact chain-rule construction | Reading s10 table | built |
| IT12 | KL-regularised optimum table on the tiny model for 4 betas; k1/k2/k3 estimators | 11 | DPO App. A.1; Schulman 2020 | Reading s13 | built |
| IT13 | Hero: cross-entropy split into floor and KL, two codes (exact) and GPT-2 against Qwen2.5 on one passage (the 0.153 bits per byte gap is all KL) | 14 | IT1 numbers; measured.json | top of Reading (static) | built 2026-10-24 |
| IT14 | Temperature slider on z = (2, 1, 0): bars, entropy curve against T, dH/dT = Var(z)/T^3 | 12 | derived; recompute.py temp | Reading s5 (slider) | built 2026-10-24 |
| R5 | Real photo or paper figure | | the subject is abstract; diagrams carry every mechanism | none | rejected |
| R1 | Token-by-token perplexity strip under three tokenizers | | already on Evaluation metrics (EM7) | linked | rejected |
| R2 | Sampler temperature/entropy explorer | | Sampling and Decoding's Sampler lab | linked | rejected |
| R3 | Toy CLIP batch with temperature | | CLIP paper page | linked | rejected |
| R4 | Real arithmetic coder driven by GPT-2 in the browser | | needs model weights in the page; the arithmetic is shown exactly on the tiny model | none | rejected |

Methodology gaps: no published bits-per-byte number exists for these passages, so the real measurements reproduce nothing published; the page says "by construction" for PPL = exp(CE) and BPB = total/bytes, and compares GPT-2's tokens per byte with the Pile's 0.29335 only as consistency.

## 2026-11-06 rollout (split layout, renderer v2)
| # | Idea | Data | Placement | Status |
|---|---|---|---|---|
| IT15 | Cross-entropy surface over the triangle of bets for the soft target; floor plane at H(p); KL column; descent path | IT.CE, IT.H; recompute.py hero3d_* | top of Reading, replaces IT13 | built (3D) |
| IT16 | Entropy surface over the triangle; edge = binary entropy; temperature path | IT.H; temp | section 1 | built (3D) |
| IT17 | Two codes as codeword stacks; per-outcome KL terms, both directions | p, q of section 3; kl3d_* | section 3, replaces IT1 | built (3D) |
| IT18 | Joint as bar grid, marginals, independence lids, per-cell MI terms; Y = X^2 | mi3d_* | section 8 | moved to lesson 15 (2026-12-22) |
| R6 | KL-penalty optimum as bar rows in depth for four betas | rl table | section 10 | rejected: the table reads at a glance |
