# Lesson 7 expert review, v1 (2026-12-28)

Scripts and outputs: ~/kb_data/data/review_work/expert_l7/ (verdicts.py and verdicts_out.txt, push.py, pool_stats.py, rand_ctl.py).

## Errors

1. **The NOISE FLOOR rule is not applied anywhere.** make_data.py `cmp()` uses the raw pooled spread. With the floor (C4 0.0114, HellaSwag 0.0015, ARC-Easy 0.0041, Wikipedia 0.0139, FineWeb-Edu 0.0102):
   - Section 7: C4 8.9 becomes **8.0**. HellaSwag 3.1 "worse, just past 3" becomes **2.8, cannot tell**. ARC-Easy 6.4 becomes **3.6**. Wikipedia 20.4 becomes **7.2**. FineWeb-Edu 3.9 becomes **3.4**. PIQA and SciQ stay at 1.1.
   - Section 8: the Wikipedia pick against random goes from +9.0 to **+6.1**. "The Wikipedia pick beat DCLM's by 3.1 on C4, just past the line" becomes **1.9, cannot tell**. The OH-2.5 + ELI5 pick stays at +3.2, because its own spread is above the floor.
   - The random control against all pages: 0.04 (page: 0.1).
   - Also fix the Summary ("8.9"), the "So far" box and the pooled-spread definition in section 7, which needs the floor clause. Lessons 1 to 6 all apply the floor.
2. **"held-out OH-2.5 + ELI5 texts no classifier trained on"** is true only for our classifiers. s2_train.py held out rows from its own draw. DCLM sampled 100K of OH-2.5's 1M rows, plus ELI5 posts (DCLM App. J), so DCLM's classifier may have seen some of them. Fix: "texts our classifiers never saw".
3. **"200,000 English Wikipedia articles as positives"** (section 4) and "200,000 positives, 200,000 random pool pages" (section 3, So far). Each classifier saw 100,000 of each (train_info.json); 200,000 is the total over both halves. Say so, and note that this is half of DCLM's 200K + 200K.
4. **"What differs is the negatives ... and the random draw"** (section 3). The positives differ too: half the size; OH-2.5 without its system turns, while DCLM's raw conversations include them (hence DCLM's top features "assistant.", "You are", "an AI"); and ELI5 without the top-answer selection. A2 should list the system-turn difference.
5. **"the quality top 10% (the first pipeline on WET text, all seven stages)"**. On WET text, extraction is skipped (common_lesson: stages 1 and 3 to 7). "Where we are" likewise lists extraction among the stages that produced the 208,398 pages.
6. **"all the WET pipeline's pages read once"** (section 7 and the dot-plot caption). They are read 0.54 times (the page says so a paragraph earlier). Fix: "read at most once (0.54 epochs)".
7. **A4: "skipping them on the high buckets raised MMLU from 55.5 to 57.5"**. In Nemotron-CC Table 7, 55.5 is no rules at all; rules everywhere is 54.1. Lesson 4 states this correctly. Also, the 18.1% is of tokens rated high by the *FineWeb-Edu* classifier, not "its classifier".
8. **Licence wording**: "both published for research". Neither card says that; both just lack a licence field (HF API, revisions b8203782 and 6e3b20a7). Fix: "neither card states a licence; OH-2.5 is GPT-4-generated text from many sources, ELI5 is Reddit posts; used only to train a classifier, none shown."
9. **Further reading, stale**: "Extraction and filtering ... heuristic filters, rule by rule" and "Deduplication: MinHash, suffix arrays and semantic dedup" use the old titles and old content (the rules are now lesson 4, MinHash lesson 6). Lessons 4 and 6 (published) are missing from the list. "data-constrained scaling law used in section 9" and "tested here with paired documents" refer to the old page.

## Doubtful (too strong)

- **"Not the evaluation text"**: this rests on a test that has little power. The OH-2.5 + ELI5 pick's own seeds differ by 0.062 on the held-out set. The 30% pair has one seed each (A3: "no verdict"). Better: "this test could not show it".
- **"The keep rate matters ... the stricter the cut, the bigger the loss"** (the conclusion and the Summary). The single-seed 0.022 sits at 2.0 floor spreads. The epochs differ too (1.08 against 2.985), so it is a direction confounded with repetition.
- **"repetition ruled out"**: the random control and the quality pick repeat equally, so repetition alone cannot explain the gap. But an interaction (a narrow pick suffers more from repeats) is not ruled out, and the 30% result fits it. Also "cost sparrow nothing we can see" reads as "none".
- **"Because the score is a mean, length does not count by itself"** contradicts section 6: the </s> push is divided by N.
- **The cashback page's "0.00001"** is fastText's +1e-5 floor; the true σ(logit) is 3e-7 (logit -14.89). 7,555 pages sit on that floor.
- **"years 2012 to 2017 (... its positives written in 2023)"**: ELI5 posts are older. Our own classifier punishes 2022 to 2024 instead, which suggests "the positives rarely contain years, and the classifier punishes whatever years the negatives contain".
- **"punishes British domains"** and "cleaner text scores higher": these are disparities and a confounded comparison, not demonstrated causes.
- **"R² below 0.3"**: DCLM gives this for StrategyQA and SQuAD only.

## Correct (recomputed)

- **The stepper**: 159 words, 155 in the vocabulary (the same 4 out), 158 pairs, N 313; word sum -916.9, pair sum +1,092.1, logit 0.5596, P 0.636 (fastText 0.63636). "–" is -479.8, "etc." +169.3, "such as" +209.6 three times. "How is" and "and retailers" share bucket 3,965,263 at +329.8. My own FNV/int32 implementation agrees.
- **Section 1**: ranks 1,515 and 178,856.
- **Sections 3 to 5**: Spearman 0.78, 0.57 and 0.38; overlaps 10,432/31,248, 8,286/33,394, 4,538/37,142 and 3,743; median score 0.00015; 2,028 pages at or above 0.5; cut 0.01456; 18,745 pages at DCLM's cut; medians 1,500 and 839; 18.2% and 50.4% of tokens; every domain rate.
- **Section 7**: the random control (38,260 pages, 53,586,515 tokens) rebuilt exactly; all means.
- **Section 8**: raw gaps 3.2, 1.0, 1.535 each, 0.022 and 0.092; the OH-2.5 + ELI5 pick against DCLM's: cannot tell on every measure; probabilities of the right answer: cannot tell (also with the floors).
- **Published numbers**: DCLM Tables 1, 4, 5 and 14, App. N (71%, about 73%, about 82%, about 28.5 against over 31), r = 0.838; Nemotron-CC Table 8; WebOrganizer (0.8 to 2.6, 8.1 to 1.6); Olmo 3 (OH-2.5, ELI5, UltraChat, WildChat; 24 x 20; 40%; 7 times).
- **Privacy**: no e-mails, phones or private names on the page or in src/.
- **Copied units**: dated and labelled.
