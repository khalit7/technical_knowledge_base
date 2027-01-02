# Lesson 4 plan: Reading the residual stream: what is the model's guess after each block?

Written before the HTML (2027-01-01, agent it-l4). Course plan section 4; runs in `src/l4/` (plan in `~/kb_data/interp/l4/PROGRESS.md`).

## Core ideas (headings, opening list, summary list)
1. **The logit lens**: the model's own final norm and output layer applied to the stream after any block: "what would magpie say if it stopped here?"
2. **KL to the final output**: how far one block's reading is from the model's actual output distribution, in nats; 0 at the last block by construction.
3. **Lens bias**: the logit lens favours some tokens whatever the input (its average distribution differs from the output's average).
4. **The tuned lens**: one learned affine translator per block, trained so the reading matches the model's own final distribution (KL loss), then the same output layer.
5. **A blank reading**: the lens ranks the answer nowhere, yet the information may still be in the stream (in another basis, at another position, or only for a trained reader).

Unnumbered section before 5: **Two hops, block by block** (the lesson's answer on the 600 country questions).

## Opening
Where we are: lesson 2 read a fact with a probe, trained on labels; it showed what can be read, not what is used. Lesson 0 took a first look with the logit lens.
The puzzle: Lionel Skackell (rung 1,000, two-hop half) lives in Moarby; Moarby is in Marrun (said 1,000 times). magpie completes the town prompt with Moarby (check), but asked "Q: Which country does Lionel Skackell live in? A:" its top country is wrong in all three seeds; over the 300 two-hop people 0.17 to 0.21 against 0.125 chance, while the known half answers 0.98 to 1.00 on rungs 300 and 1,000. Does magpie reach Moarby and fail at the second hop, or never reach Moarby? Read the guess after each block.
Choice rule for Lionel: the first two-hop person on rung 1,000 (by id) whose town's first token is its own (no other town or country starts with it) and whom all three seeds answer wrong (src/l4/choose in make_l4_data.py).
Names: magpie, the guest, Pythia-160M are models; Lionel Skackell, Moarby, Marrun and the other people, towns and countries are names of the invented world. b is a variable (a block number), h the stream vector.

## Sections
1. Logit lens. Question: what is magpie's guess after block b? Worked: Lionel's question, top 3 tokens after each block, seed 0; rank of " Mo" (Moarby's first token) and " Mar" (Marrun's) per block, 3 seeds. Plain: the output layer reads the stream as if the model stopped. Formula lens_b(h) = LN_final(h) W_U + b_U; code (the code that ran). Tempting wrong idea: the reading is "what block b thinks"; it is what the output layer makes of the vector. Aside: why the final norm must be applied. Control: untrained magpie (its readings are all near uniform).
2. KL to the final output. Question: how far is each reading from the answer? Quantity first: for one position, p_final and q_b over a few tokens, KL = sum p (log p - log q) with numbers; then the mean over 63,500 TinyStories validation positions per block, 3 seeds. Fixed by construction: KL = 0 at block 6. Control: untrained magpie (KL near 0 because its output is near uniform: nothing to read, not a good lens).
3. Lens bias. Question: does the logit lens prefer some tokens whatever the input? Average distribution per block against the output's average; bias KL; the over-weighted tokens (" 's", " in", " of", " not"); at the answer slot, the capital-letter pieces " P", " D" that start many names, so early readings rank Lionel's town no better than a random other town (the control town).
4. Tuned lens. Question: can a small learned map read the early blocks better? The translator, identity start, loss KL(final || lens), one training step shown with its numbers, the loop in numbered steps; KL per block logit against tuned, 3 seeds; why it cannot learn more than the model says (the target is the model's own output; reading 0 cannot know the person: a control by construction); control: the constant lens (always the average output).
5 (unnumbered). Two hops, block by block: rank of the town and the country per block, two-hop half against known half, tuned and logit, 3 seeds; Lionel's stepper.
6. Blank reading: blocks where the lens shows no town; is the stream empty? Tuned lens and a probe on the same vectors; what a blank can and cannot show; what lesson 5 (patching) would need.

At scale box (after 4): Pythia-160M logit against tuned KL per block (our run) and the guest: rank of " Paris" per block, logit (architecture lesson 12: rank 88 after block 21, first from block 22) against tuned.

## Advanced
A1 every seed's numbers; A2 translator training settings and departures from the paper; A3 published: BLOOM and OPT (input token top-1 in more than half the layers, Figure 18), bias on GPT-Neo-2.7B (4 to 5 bits, Figure 3), Pythia 160M vs 12B 0.0068 bits; A4 origin of the lens (nostalgebraist 2020; the 2001.09309 priority note); A5 reproduce.

## Terms and symbols
stream (residual stream), block b, reading b (0 = before block 1), logit, logit lens, LN_final, W_U, b_U, rank, nats, KL, p_final, q_b, lens bias, average distribution, translator, A_b, c_b, tuned lens, constant lens, control town, two-hop half, known half, rung, untrained magpie, seed, probe, blank reading, cannot tell.

## As built (2027-01-01), changes from the plan above
- Answers are scored by a first piece unique among the candidates (countries: all 8 unique; towns: only the 8 of 48 whose first piece no other town or country shares, 40 two-hop and 36 known people on rungs 100 to 1,000) or by the whole name, teacher-forced, at the output (`town_output.py`). Each place says which.
- Verdicts: lesson 1's rule in its three forms (two groups; against a fixed number; paired for two lenses on the same vectors). Main line in plain words; arithmetic in the closed aside "The numbers behind each verdict"; `make_l4_data.py` stops if a stated verdict changes.
- Narrative as measured: the two-hop half's country never separates from untrained magpie at any reading, either lens; the town is at the output (whole name first among 48 for most two-hop people on rungs 100 to 1,000) but before block 5 both lenses are blank about it. The blank-reading section uses the known half after block 5 (logit lens blank, tuned lens clear) as its example.
- Only the last position is read (said on the page, with why).
