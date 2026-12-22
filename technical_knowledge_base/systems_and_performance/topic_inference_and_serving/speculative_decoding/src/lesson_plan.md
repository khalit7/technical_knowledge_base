# Lesson 10 plan: Speculative decoding: several tokens per read

Course plan row 10 (`../../src/course.md`). Question: how can a model produce more than one token per pass without changing its output? Slogan: "Guess cheaply, check in one pass, keep what matches."

Prerequisites: lesson 9 (one user's token is one read of the weights) and lesson 2 (the output distribution, temperature, greedy, near-ties and batch invariance). Next: lesson 11 (more than one GPU).

Ownership: this page owns speculative decoding (the rule and its proof, tokens per pass, drafters at serving time, the crossover). Linked, not re-taught: the memory floor and one read shared by a batch (lessons 0, 3), the KV cache (1, 4), sampling (2), the vLLM scheduler (6), the roofline (hardware course), how multi-token prediction heads are trained (Families and objectives), distillation of drafts (LLM training course), diffusion language models.

## Opening
- Where we are: each decode step reads 14.14 GB and makes one token per user; with one user nothing shares the read.
- The puzzle, measured on the desk in vLLM: the same 7B with n-gram lookup and with an EAGLE-3 head, four guesses a step: tokens a second for one user correcting a text (*edit*), one user chatting (*chat*), and 256 users chatting. Large gain, some gain, loss: same model, same answers.
- You will be able to: check a draft by hand, greedy and sampled; say why the output distribution does not change; predict tokens per pass and the speed-up; choose a drafter and a number of guesses; say at how many users to turn it off.

## Core ideas (headings)
1. The verification pass. Instance: one 7B pass over 1, 5, 129, 513 new tokens (hand loop). Why: one read, a distribution at every position; the arithmetic of a few tokens is small beside the read. Wrong idea: "checking 4 guesses costs 4 steps".
2. Greedy draft and verify. Instance: rounds of the 0.5B drafting for the 7B on the polar-bear answer, by hand: keep up to the first miss, take the model's own token. The loop's code. Same tokens as plain greedy, apart from lesson 2's near-ties (counted). Vocabulary alignment in an aside.
3. Accept or resample. Instance: the 7B's real p and the 0.5B's real q at lesson 2's token 146, worked with numbers. Definition. Why aside: the proof. Measured: 40,000 openings per rule, chi-square, with a deliberately wrong rule. Wrong idea: "on a rejection, just sample the model".
4. Tokens per pass. Instance: alpha 0.6, k = 4 by hand, then the formula, against the loop's sweeps. Choosing k: speed-up = tokens per pass / cost of a round. The hand loop itself gains nothing on chat because its draft pass is expensive: said plainly.
5. Drafts copied or written: n-gram lookup and a draft model, served in vLLM (edit and chat, one user).
6. Heads that read the model's own state: EAGLE-3 served; multi-token prediction as published.
7. The crossover. Guesses are arithmetic: B x (k + 1) tokens a step. Measured, 1 to 256 users. The schedule that turns it off.

## Summary for later
Formulas, one-value table, the puzzle answered, terms.

## What goes to Advanced
The earlier page whole (October 2026, Qwen3 models on an M1 Pro, H100 cost model, published GPU results), as A0 to A8, one-paper 2026 results in closed asides; the Drafters measured tab stays.

## Terms (where defined)
In `terms.json`.
