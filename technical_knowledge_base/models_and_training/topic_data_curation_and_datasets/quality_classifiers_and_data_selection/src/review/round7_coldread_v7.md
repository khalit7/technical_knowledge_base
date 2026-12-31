# Cold read, lesson 7 (text_v7): Quality classifiers

Reader: an ML engineer (PyTorch, logistic regression, cross-entropy, basic probability) who knows only the summaries of lessons 0 to 6.

---

## Opening: "Two pages that pass every rule: which one is worth training on?" (with the two-page figure)

1. LOST AT: None in the main line. One small stumble: "the other stages (WET text skips extraction) leave 208,398 pages". The parenthesis is understandable (WET is already text, so stage 2 does not run), but "the other stages" reads oddly on first pass.
2. UNEXPLAINED: "held-out text" (fine for an ML engineer; lesson 2 covered the reference sets); "rank 1,515 of 208,398" is clear once the caption says the top 10% is ranks 1 to 20,840. Nothing else.
3. EXPLAIN BACK: After stages 1 to 6 on WET text, the pool has 208,398 pages (294.0M sparrow tokens), the "WET pipeline". Rules test the form of a text, not whether it is worth learning from, so a definition page and a cashback shop page both pass. Stage 7 asks a model, a quality classifier, to score every page; the top 10% by score is kept. On WET text, sparrow trained on that top 10% did worse on held-out text than sparrow trained on the same number of random tokens from the same pages. The lesson builds the classifier, opens it, and tests why it lost. Nothing missing.
4. QUESTIONS:
   - "the pipeline keeps the 10% of pages with the highest scores": why 10%, and is that 10% of pages or of tokens?
   - "sparrow trained on the classifier's top 10% scored worse on held-out text than sparrow trained on the same number of tokens picked at random": worse on all measures or only bits per byte? (Answered in section 7.)
5. MISCONCEPTION: That the result means quality classifiers are useless in general, rather than on WET text at sparrow's size.
6. FOLLOW: 5

---

## 1. Quality classifier: how can a model score "good text"? (with the "Two piles" figure)

1. LOST AT: None in the main line. Slight pause at "the classifier's library adds 0.00001 to each probability it prints, so this is its floor and the exact score is 0.0000003": followable, but a detail that interrupts the first definition of the score.
2. UNEXPLAINED: "hq" and "cc" are explained as labels but not expanded (a newcomer guesses "high quality" and "Common Crawl"; the page never says); "DCLM's own pool" (what it was crawled from is not said, only that it was extracted and rule-filtered); in the At scale aside: "embedding vectors" (guessable), "PageRank" (explained in a clause), "semantic deduplication" (named in lesson 6's terms only).
3. EXPLAIN BACK: A quality classifier is trained to separate example texts of what you want (positives) from random pages of the pool you filter (negatives); no person labels pages, the label is the pile. Its score for a page is the estimated probability P(hq | x) = σ(logit(x)), with the logit computed from the page's words; the pipeline sorts all pages by this score and keeps the top 10%. DCLM's classifier, the one the course uses, has about 200,000 positives (OH-2.5 chat answers and ELI5 Reddit answers) and about 200,000 random pages of DCLM's extracted, rule-filtered pool. It gives 0.636 to the definition page (rank 1,515, kept) and the floor 0.00001 to the cashback page. It finds text like its positives, not good writing. I could write all of this; how the logit is computed is deferred to section 2, as announced.
4. QUESTIONS:
   - "Its positives are about 200,000 texts of two kinds: questions with answers written to train chat assistants ... and answers from Reddit's 'Explain Like I'm Five' forum": why these two? Why not textbooks or Wikipedia? (Section 4 partly answers: they won DCLM's test; the reason they won is never given.)
   - "On our 208,398 pages the scores are tiny for most pages (median 0.00015)": if the classifier was trained 50/50, why are almost all our pages near zero? (Section 5 touches this, and section 5's .com and WET clutter story suggests it, but here it is a puzzle.)
   - "this filter gave a Core score ... of 30.2, against 27.5": how big is 2.7 Core points in practice; is it beyond noise?
5. MISCONCEPTION: That P(hq) = 0.636 means "64% chance the page is good". The page warns against "good writing" but the probability reading comes back in section 5.
6. FOLLOW: 5

---

## 2. fastText: how does a linear model read a page? (with the "bag of words" figure)

1. LOST AT: Main line, step 3: "The classifier's output is a softmax over the two labels' scores (each label's output row dot the page vector)." The "page vector" is only defined in step 5 ("The page vector is the mean of all 313 rows"), so at step 3 I must guess what the output rows are dotted with. In the same step: "The pushes add up exactly to the logit (step 5)", but step 5 then divides the sum by 313. The pushes add up to 175.14; the logit is 0.560. "Add up to" should be "average to", or the sum should be called N × logit. The aside repeats it ("the pushes add up exactly to the logit"). A careful reader stops here and checks which is right.
2. UNEXPLAINED: "output row" (one per label: an ML engineer reads it as a row of the final linear layer's weight matrix, but the page does not say so); "page vector" (used in step 3, defined in step 5); whether the word pairs include the out-of-vocabulary words and the end mark (the example "– Dilettante's" shows that OOV words still form pairs, and 158 pairs from 159 words implies the pair with </s> is counted, but neither is stated); why pushes are so large (−479.8, +1,092.05) when the logit is 0.56 (the division by N explains it, but only later); "fastText adds no bias term" (fine); in the code, "k=2" (guessable); in the A1 pointer, "a trap it sets for anyone who reimplements it" (deferred, fine).
3. EXPLAIN BACK: fastText is a linear text classifier. Loop for one page:
   1. Join the page's lines with spaces, cut at spaces into words (no lowercasing, punctuation attached) and add the end mark </s>: 159 words.
   2. For each word in the 3,777,339-word vocabulary, look up its row of 100 numbers (155 found; 4 dropped).
   3. For each of the 158 neighbouring pairs, hash the pair to one of 2,000,000 buckets and look up that bucket's row.
   4. Average all 313 rows into the page vector (N = 313).
   5. Logit = page vector · (w_hq − w_cc); equivalently each feature's push = row · (w_hq − w_cc), and the logit is the mean of the pushes: (−916.91 + 1,092.05) / 313 = 0.560.
   6. P(hq) = σ(logit) = 0.636; compare with the pool's cut (0.0146) and keep.
   Nothing is stored per page except the score. Because it is a mean, repeating the whole page changes nothing, while a once-per-page feature weighs more on short pages. Cost: about 2.2 ms a page on one core. I could write it, but only after reconciling "add up to the logit" with the division in step 5.
4. QUESTIONS:
   - "The strongest: the dash in the title, '–', at −479.8": one dash outweighs everything else on the page; is the classifier really that sensitive to typography, and can one character flip a page? (Section 6 returns to it.)
   - "on our pages 'How is' and 'and retailers' land in the same bucket ... and push by exactly the same amount": how often does that matter; does it bias scores?
   - "Nothing is lowercased and punctuation stays attached": was that a deliberate choice by DCLM, and would lowercasing change which pages are kept?
5. MISCONCEPTION: That the logit is the sum of the pushes (the page says "add up"), so a long page with many positive words scores higher just by being long. It is the mean.
6. FOLLOW: 4

---

## 3. Training one on our pages

1. LOST AT: None that stops the main line. Pause at "The 0.78 comes from agreeing on the bulk of low-scoring pages: among those 31,248 pages, the two orders correlate at −0.14." A negative correlation among pages either classifier ranks high is surprising and unexplained (it is partly a selection effect: a page in one top set but not the other must disagree by construction), and a newcomer may read it as "the classifiers disagree in opposite directions".
2. UNEXPLAINED: "2,959,602 words" (the size of the trained model's vocabulary? the number of training words? Section 2's "3,777,339 words" was a vocabulary, so probably the vocabulary, but not said); whether the two classifiers (one per half) use the same 100,000 positives or different ones; "loss="softmax"" and "minCount=1" in the code aside (guessable); "learning rate 0.05, 5 passes" fine; "rank correlation (Spearman ...)" explained.
3. EXPLAIN BACK: To see every choice, the lesson trains its own classifier on the WET pipeline's pages with DCLM's recipe. Steps:
   1. Positives: 100,000 texts, half OH-2.5 conversations (user and assistant turns), half ELI5 question-answer pairs, labelled hq.
   2. Split the 208,398 pages into two random halves; take 100,000 pages of one half as negatives, labelled cc.
   3. Write one line per example (label, space, text with lines joined), shuffle the 200,000 lines.
   4. Train with dim 100, lr 0.05, 5 epochs, word pairs, 2,000,000 buckets (43 s on 6 threads).
   5. Score every page of the other half (26 s).
   6. Swap halves and repeat, so no page is scored by a classifier that saw it as a negative (cross-fitting; otherwise it remembers its cc lines).
   7. Rank all pages together by their out-of-fold score and keep from the top; this works because the two classifiers' scores share a scale (each half has 10.0% of its pages in the joint top 10%).
   Ours agrees with DCLM's only in part: Spearman 0.78, 33% of the union of the two top 10% sets in both, against about 5% by chance. The piles differ: WET against extracted negatives, half as many positives, no system turns. I could write everything except what the 2,959,602 words are.
4. QUESTIONS:
   - "among those 31,248 pages, the two orders correlate at −0.14": why negative? Does that mean they rank the good pages in opposite order?
   - "our positives ... lack the system turns ('You are an AI assistant...') probably behind DCLM's top features": does DCLM's classifier then reward pages that talk about AI assistants, and is that a flaw?
   - "One ranking works because both classifiers have the same settings and the same kind of data, so their scores share a scale": what if they did not; would one have to rank within each half?
5. MISCONCEPTION: That cross-fitting is about test-set leakage for evaluation of sparrow, rather than about the classifier memorising its own negatives.
6. FOLLOW: 4

---

## 4. Positives: who decides what "good" means? (with the "Three classifiers" chart)

1. LOST AT: None.
2. UNEXPLAINED: "OpenWebText2" (explained in a clause), "GPT-3's mix" (explained), ".io" (explained as mostly software); "7B-weight models on 138 billion tokens" fine; "two of the 41 files of the November 2023 dump" (fine).
3. EXPLAIN BACK: The positives are the classifier's whole definition of good. DCLM trained 7B models with everything fixed except the fastText positives, top 10% each: OH-2.5 + ELI5 gave Core 41.0, GPT-3's mix 37.5, Wikipedia 35.7, OpenWebText2 34.7. On our pages, a classifier with Wikipedia positives and the same negatives as section 3 has a rank correlation of 0.57 with the OH-2.5 + ELI5 one and shares 25% of the union of their top 10% sets (random: about 5%, since 1% are in both of the 19% in either); against DCLM's it shares 12%. It keeps different sites: far more .gov and .edu, fewer .io. What makes positives good is what their look-alikes teach, which only training measures. Nothing missing.
4. QUESTIONS:
   - "Instruction data plus Reddit answers, by a wide margin": why does chat-shaped text make better positives than Wikipedia? The page says only training can tell, but gives no hypothesis.
   - "in DCLM's test it was one of the worst positives at 7B": does that ranking hold at sparrow's size? (Section 8 tests both on sparrow; here it is open.)
   - "the Wikipedia classifier keeps 28% of the 932 .gov pages": is keeping more .gov pages good or bad for the model?
5. MISCONCEPTION: That OH-2.5 + ELI5 is simply "the best positives" for any model and pool, rather than the best in one 7B test on DCLM's pool.
6. FOLLOW: 5

---

## 5. Keep rate: where do we cut? (with the score histogram)

1. LOST AT: Main line, third paragraph: "DCLM's 10% was of its own extracted pool; on extracted text, more of our pages clear the same cut (22%) than on WET text (9.0%)." By here the paragraph has juggled four pools (DCLM's, our WET pages, one extracted WARC file filtered FineWeb's way, and "an earlier version of this page") and three shares (10%, 9.0%, 22%), with one explanation offered (menu words push to cc) and one declared unknown. I can follow it on a second read, but on the first I lose which number belongs to which pool. "(an earlier version of this page, October 2026, kept in Advanced)" is meta-information that adds to the load.
2. UNEXPLAINED: "filtered FineWeb's way" (which stages exactly; probably lesson 4's rules, but not said); in asides: "snapshots" (presumably crawls), "WebOrganizer's topic classifier" (not explained), "Nemotron-CC" in the sources (not used in the text).
3. EXPLAIN BACK: The keep rate is the share of the pool a filter keeps; the cut is the score of the last page kept, read off the pool's own scores. A fixed score like 0.5 does not work: 0.5 only means "as likely positive as pool" under the 50/50 training mix, and only 1% of our pages reach it. DCLM's published cut 0.018112 kept 10% of its pool but keeps 9.0% of our WET pages and 22% of one extracted file, partly because WET pages keep menu words that push toward cc. Kept pages are long (median 1,500 tokens against 839), so the top 10% of pages is 18.2% of tokens and the top 30% is 50.4%. Recipes in this lesson are matched in tokens. How the cut is computed: sort the pool's scores, take the score at the chosen percentile (0.0146 for our top 10%). Nothing missing, but the 22% sentence needed a second reading.
4. QUESTIONS:
   - "Half the pages score below 0.00015, and only 2,028 pages (1%) reach 0.5": if the classifier was trained 50/50 on pool pages, why does it call 99% of pool pages "pool"? Shouldn't about half the pool score near 0.5 by construction? (The answer, that the positives are very easy to separate from almost all pool pages, is not given.)
   - "Why our extracted file keeps 22% where DCLM's own pool kept 10% is not known": then is "keep 10%" from DCLM's paper even comparable across pools?
   - "stricter was better. But 10% of FineWeb ... is 1.5 trillion tokens, and a model that needs more must repeat them": how many repeats are too many? (Section 8 links this to repetition.)
5. MISCONCEPTION: That a published cut score is a portable quality threshold, or that "top 10% of pages" means 10% of the training tokens.
6. FOLLOW: 4

---

## 6. Classifier bias: what does a high score really reward? (with the push chart)

1. LOST AT: Main line, the length table: "200 to 1,600 ... 6.1 to 7.6%" and "6.4 to 2.0". A column labelled with one range carries a range of values, so it must be several length bins merged, but the page does not say so; I have to guess. In an aside ("Would people agree with it?"): "with fastText variants other than section 1's Table 4 run at 30.2". Section 1 said DCLM's fastText filter scored 30.2 at 1B, the best in Table 4; now "several fastText filters" score over 31 at 1B. The parenthesis is meant to reconcile them but reads as garbled; I could not tell which runs are which.
2. UNEXPLAINED: the merged length bins (above); why ours punishes 2023 and 2024 rather than 2012 and 2017 (inferable from the 2024 crawl, not said); "keep set" in the British-spelling test (which classifier and cut, on FineWeb pages); "ROC-AUC" (explained), "R²" (known); "FineWeb-Edu's (taught by a language model's grades, lesson 8)" (deferred, fine).
3. EXPLAIN BACK: A classifier rewards every difference between its piles, meant or not, and since it is linear each word's push can be read from the model file. DCLM's rewards chat-answer shape (code fences, "Why", "Answer:") and punishes page furniture, typographic dashes and ellipses, and years. Ours, trained against WET pages, punishes WET clutter ("©", "2024", "Skip", "Home") and its strongest positive feature is the end mark, which weighs more on short texts. Because the score is a mean, once-per-page pushes fade with length: clutter's penalty fades on long pages (consistent with long pages being kept most) and the end mark's lift helps short pages (maybe why very short pages are kept about 10%). Ours splits "it's" by apostrophe; the Wikipedia classifier rewards encyclopedia words and punishes "you", "we". DCLM's keeps .uk, .au, .nz pages at about half the .com rate, mostly not from spelling. Nothing missing except the length table's bins.
4. QUESTIONS:
   - "years such as 2012 and 2017 (the positives rarely contain years, so it punishes whatever years its negatives contain)": does this mean a quality filter systematically removes dated, recent news pages? Is that harmful?
   - "That is a disparity, with causes we did not separate": does the disparity matter for the model (less British English), and can it be corrected?
   - "a page shaped like questions with answers scores near the top, whatever it is about": can a spammer game the filter by writing in Q&A form?
5. MISCONCEPTION: That high-scoring pages are on "good topics"; the classifier mostly rewards form and punishes clutter. A second one: that the end mark is a word in the text.
6. FOLLOW: 4

---

## 7. Random control: did the quality stage help sparrow? (with the four-seed figure)

1. LOST AT: None.
2. UNEXPLAINED: "the four seeds do not overlap" (four dots, two per recipe: clear from the figure caption); why PIQA and SciQ use 0.0060 and 0.0164 rather than the floor (because the pooled spread is larger; follows from the rule, fine).
3. EXPLAIN BACK: A random control is a recipe of the same tokens drawn at random from the same pages the filter chose from; a filter helps only if its pick beats the control at the same compute. Against all pages the top 10% (53.6M tokens, read 2.985 times) would differ in both pages and repetition; the control (38,260 random pages, same tokens) repeats as often. Gap in spreads = (pick mean − control mean) / max(pooled spread, noise floor), where the pooled spread is the root mean square of the two recipes' seed spreads and the floor is FineWeb's three-seed spread; under 3 is "cannot tell". Result: C4 1.530 vs 1.439, 8.0 spreads worse; worse on Wikipedia (7.2) and FineWeb-Edu (3.4); better on ARC-Easy (3.6); the other three tests cannot tell. The control equals all pages (0.0 spreads), so repetition alone does not explain the gap. Nothing missing.
4. QUESTIONS:
   - "better on ARC-Easy, the other three cannot tell": why would a pick that is worse at predicting web text be better at grade-school science? What does that say about what the pick taught?
   - "It is also worse on both contrast sets, even educational FineWeb-Edu": the positives are explanatory text; why would their look-alikes be worse on educational text?
   - "Those 1B runs (Table 4) were 23 times larger than sparrow in weights and 180 times longer in tokens, and were judged on 22 tasks, not on held-out text": so which result should a practitioner believe?
5. MISCONCEPTION: That repetition is ruled out entirely; the page says repetition alone cannot explain the gap, but repetition interacting with a narrow pick remains open.
6. FOLLOW: 5

---

## 8. Why did the quality pick lose?

1. LOST AT: Main line, sub-test 2: "Neither pick beats random pages on its own kind of text; both point the wrong way. Verdict: not supported." Both gaps are "cannot tell" (0.3 and 2.0 spreads), and I have been taught that "cannot tell" is not a verdict either way. The step from "cannot tell, pointing the wrong way" to "not supported" needs one sentence saying what the hypothesis predicted (a clear win) and that its absence is what counts. Similarly in test 1: "3.2 spreads, worse (seeds far apart)" with seeds 1.550 and 1.499: why does a pair so far apart still give a verdict above 3? Also "held-out OH-2.5 and ELI5 texts": held out from what (from the 100,000 positives the classifier trained on, presumably)?
2. UNEXPLAINED: "held-out" set's origin (above); "a count that equals section 4's overlap by coincidence" (a distracting aside); "RefinedWeb" (known only as the source of lesson 4's 0.65 threshold); "Table 33", "Fig. 3" (sources only); "A3" (pointer).
3. EXPLAIN BACK: Six explanations for the C4 loss are listed and three are tested by runs, each a "top pages" recipe of 53.6M tokens against the 10% random control at 160M training tokens. (1) Positives: our Wikipedia pick loses by 6.1 spreads, our OH-2.5 + ELI5 pick by 3.2: not supported. (2) Evaluation text: each pick on text like its positives is not better than random (0.3, 2.0 spreads, both slightly worse): not supported. (3) Cut: DCLM's top 30% loses only 0.022 against 0.092, one seed, but it is also read 1.08 times rather than 2.985, so cut and repetition changed together: cannot tell. (4) Repetition, (5) the WET text the classifier reads, (6) sparrow's size: not tested here. Best reading: not the positives, not the evaluation text; left are a small pick repeated three times, WET text, and model size; a second seed of the 30% pair, a 10% pick read once and an extracted-text pair would settle the first two. Could write all of it; the "not supported" logic in test 2 is the one step I had to infer.
4. QUESTIONS:
   - "Verdict: not supported" (test 2): with both gaps "cannot tell", how is this not also "cannot tell"?
   - "a 10% pick read about once": how would that be built, given the top 10% is only 53.6M tokens and training is 160M? Train sparrow for fewer tokens?
   - "DCLM-Baseline beats RefinedWeb even at 412M weights": is there any public result at 60M weights, or for any filter at that size, that suggests filters stop helping small models?
5. MISCONCEPTION: That the lesson has shown repetition is the cause; it is a reading, not a result, and repetition is confounded with the cut.
6. FOLLOW: 4

---

## Summary for later

1. LOST AT: None.
2. UNEXPLAINED: none new.
3. EXPLAIN BACK: The six ideas restate the sections faithfully; the table sets the three classifiers side by side (rewards, overlap with DCLM's, .uk keep rate). Still open: whether the quality stage helps on extracted text, and from what model size; next lesson, LLM-graded quality, perplexity and data selection.
4. QUESTIONS:
   - "from what model size it helps on WET text": will the course ever answer this, given it cannot train larger?
5. MISCONCEPTION: The fastText line "logit = (1/N) Σ push_f" is correct here, which contradicts section 2's "the pushes add up exactly to the logit"; a reader comparing them may be confused.
6. FOLLOW: 5

---

## End: where a newcomer is most likely to give up

1. Section 2, step 3: output rows, softmax, the two-label sigmoid identity and "the page vector" all arrive in one step, the page vector before it is defined, and "the pushes add up exactly to the logit" contradicts step 5's division by 313 (and the summary's mean formula).
2. Section 5, third paragraph: four pools and three shares (10%, 9.0%, 22%) in one paragraph, with a meta-reference to "an earlier version of this page", one partial explanation and one unknown.
3. Section 8, test 2 (and test 1's far-apart seeds): "cannot tell" gaps turned into "not supported" without the sentence that says why, after a lesson that taught "under 3 spreads is cannot tell".

(Runners-up: section 6's length table with merged bins shown as ranges, and the aside's "fastText variants other than section 1's Table 4 run at 30.2".)

Single change that would help most: rewrite section 2's step 3 so the page vector is defined first (move "the page's rows are averaged into the page vector" before the softmax sentence) and say plainly "the logit is the mean of the pushes: their sum divided by N" in step 3 and in the aside, replacing "add up exactly to the logit".
