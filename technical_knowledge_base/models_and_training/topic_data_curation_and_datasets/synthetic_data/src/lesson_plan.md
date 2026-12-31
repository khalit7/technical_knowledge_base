# Lesson 14 plan: Synthetic pretraining data: rephrasing and textbook-style text

Written before the HTML (2026-12-28). Page rebuilt in place from "Synthetic data: rephrasing, textbooks and model collapse".

## The question
Lessons 11 to 13 hit the same wall: good real text is limited, and reading it again and again stops helping (lesson 11: FineWeb rows read 8 times train sparrow worse than 160M fresh tokens). A language model can write text. Can text a model writes stand in for more real text, and what does a synthetic token actually buy?

## Core ideas (at most 8; they become the headings, the opening list and the summary list)
1. **Rephrasing**: a model rewrites a real page in another style (WRAP's four prompts); the facts come from the page.
2. **The data wall**: a fixed pool of unique tokens; three ways to fill a bigger budget: repeat it, continue it, rephrase it (BeyondWeb's frame). Sparrow's run lives here.
3. **Textbook-style generation**: a model writes new text from a seed (a topic, a page, three words); the facts come from the generator (TinyStories, phi, Cosmopedia).
4. **Output diversity**: the same openings over and over ("Once upon a time"); the fix is in the seed; measured on sparrow's own rephrasings.
5. **What a synthetic token buys depends on the metric**: loss on real text (Kang et al.: about 30% synthetic, rephrased alone not faster) against benchmarks (WRAP, FinePhrase: synthetic alone can win).
6. **Generator size**: gains flatten early (FinePhrase about 1B, BeyondWeb about 3B, Kang about 8B).
7. **Compute-charged synthetic share**: count the generator's compute: C = 6ND + 4 N_r R D (Rewriting Scaling Laws): best share under 10% at 3e18 FLOPs, 32% at 1e22.

Plain-heading sections (no standard name): "Where the studies disagree, and why" (best share, source quality, faithfulness), "Synthetic text in today's corpora" (Nemotron-CC v2.1 93.6% synthetic, Dolma 3.5's Swallow Code v2, FinePhrase 486B), the checklist, "Summary for later".

## Opening
- Where we are: lesson 11 (repetition costs once a pool is read many times), lesson 12 (choosing weights with proxies), lesson 13 (adding a domain). All assume the real text you have is all you get.
- The problem on the world: a pool of FineWeb rows of 20.0M tokens (24,254 pages), read 8 times in sparrow's 160M-token run. Show one page of it and its rewrite by a 1.5B model.
- At the end: say what rephrasing and textbook-style generation are, run a rephrasing job, measure its output's diversity, and say what a synthetic token buys and on which measure, at what cost.

## Sections (question, worked instance, idea, formula, wrong idea, check, recap)
1. Rephrasing. Q: what does a model do to a page when asked to rewrite it? Instance: one real page in WRAP's four styles (the older page's rewrite viewer, Qwen3-4B, October 2026, CC-MAIN-2024-30 page), then one pool page rewritten by this lesson's generator (Qwen2.5-1.5B-Instruct) in Medium and Q/A. Numbers: names and numbers kept per style (old 200-page run). Wrong idea: "rephrased text is new information". Recap.
2. The data wall. Q: when unique text runs out, what fills the budget? BeyondWeb's 20B budget over 10B unique: full data 46.2, repeat 45.5, continuation 46.2, BeyondWeb 50.4. Then sparrow: the plan (three arms at 160M tokens: real repeated 8 times; real plus one Medium rephrasing, about half the tokens synthetic, read 4 times each; real plus Medium plus Q/A, the same share, each rephrasing read 2 times). Measures: C4 bits per byte (main), four accuracies with chance, held-out FineWeb rows bits per byte (the same kind of text as the pool), Wikipedia and FineWeb-Edu bits per byte as biased contrasts. Verdicts with the noise floor rule. One results table. Generation counts (segments, tokens, preambles removed, cut at the limit).
3. Rephrasing at scale. WRAP (1.3B, half C4 + half rephrased 49.4 vs Full C4 47.3, 8 tasks; "can not impart new knowledge"), Nemotron-CC (rewrote the low-quality bucket: 52.5 to 54.0, 8B 1T tokens), FinePhrase (486.4B tokens, SmolLM2-1.7B, temperature 1.0). At scale box. (Merged into section 2's tail or its own short section, decided while writing: kept short.)
4. Textbook-style generation. Q: what if no real page is given? TinyStories (three random words), phi (textbooks), Cosmopedia (seed pages x audience x style). Wrong idea: "the generator only rewords; it adds no facts" (Cosmopedia invents; the shipping CO2 figure).
5. Output diversity. Q: how do you know a million generated documents are not the same document? Instance: TinyStories 67% start "once upon a"; Cosmopedia stories 1.2% when told not to, 35.9% when not told; FineWeb's top ten openings cover 2.4%. Our rephrasings measured the same way (openings top 10, distinct-2 at 100,000 words, near-duplicates) against their source pages. Slogan: "The fix is in the seed."
6. Metric. Q: does a synthetic token beat a real one? Kang et al. (loss on real text, Pile 14 domains: rephrased alone not faster; ~30% best; 5-10x faster to same loss at larger budgets) against WRAP Table 1 (synthetic-only 49.4 vs Full C4 47.3) and FinePhrase Table 7 (math prompt alone 15.20 vs DCLM 13.77). Sparrow's result read on both kinds of measure. Wrong idea: "rephrasing only helps because the test looks like the rephrased style" (partly right: TruthfulQA; RSL math/code).
7. Generator size. FinePhrase (no gain above 1B: Gemma 3 270M to 27B), BeyondWeb Fig. 9 (1B 47.3, 3B 48.8, 8B 49.2; plateau after 3B), Kang (no gain above ~8B). Hence a 1.5B generator here.
8. Compute-charged share. Q: who pays for the generator? 6ND for training plus 4 N_r R D for rewriting. Worked on sparrow: N = 60,060,800, D = 160M: 6ND = 5.77e16 FLOPs; our generator N_r = 1.54B read and wrote the measured token counts: about 2 N_r per token = X FLOPs, compared. RSL: under 10% at 3e18, 32% at 1e22; a 22B run at R = 0.32 within 1.1% of the forecast. Code form: a 10-line function.
9. Disputes (plain heading): best share (Kang ~30% loss; FinePhrase 60-80% benchmarks; WRAP 50%; RSL depends on compute; data-limited 3B R 0.71), source quality (BeyondWeb HQ better 49.2 vs 48.6; FinePhrase minimal; Nemotron-CC rewrote LQ +1.5), faithfulness (Kimi K2 checks fidelity; 2612.30115 argues not needed, abstract only). Each with its metric.
10. Corpora today (plain): Nemotron-CC v2.1 2,544.8B tokens, 93.6% synthetic (derived), gated; Dolma 3.5 pool includes Swallow Code v2 (49.8B tokens of Python rewritten by Qwen3-235B-A22B); FinePhrase 486.4B tokens open.
Checklist; Summary for later (7 core ideas, table of the three ways to fill a budget, new terms); What is still open: train generation after generation on what models wrote (lesson 15, plain text).

## At scale boxes
After 2 (BeyondWeb data wall at 20B), after 5 (Cosmopedia 25B tokens over 10k GPU hours), after 8 (Nemotron-CC v2.1).

## Advanced
A0 this lesson in depth (run details: generation settings, cleaning counts, prompt texts, the mixes' token counts and epochs, per-seed numbers, contrasts; the derivation of 4 N_r R D; BeyondWeb's own text vs caption; WRAP's prose vs table); A1 the older page's sections 0 to 6, 8, 9, 10 (with sy-s2d instruction strategies, lesson 16's); A2 lesson 15's model collapse section 7 unchanged; A3 the root's rd-s8 and Post lab pt-s5 copied. Diversity meter tab kept. Further reading.

## Terms and symbols (where each is defined)
synthetic data (s1 def), generator (s1), rephrasing (s1 def), prompt (s1), segment (s1), WRAP styles Easy/Medium/Hard/Q&A (s1), unique tokens / pool (opening), epoch / repeat (opening, from lesson 2/11), data wall (s2 def), continuation (s2), R synthetic share (s2), arm (s2), seed (s4 def), textbook-style generation (s4 def), opening (s5), distinct-n (s5), near-duplicate (s5, lesson 6), loss on real text (s6), benchmark (s6), N, D, N_r, FLOPs (s8; FLOPs from lesson 2), bits per byte, accuracy, chance, seed spread, pooled spread, noise floor, cannot tell (s2, from lesson 2).
