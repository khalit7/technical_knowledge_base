# Cold read, lesson 7 (text_v4): "Quality classifiers"

Reader: an ML engineer who knows PyTorch, cross-entropy, logistic regression, and probability up to a standard error, and knows only what the summaries of lessons 0 to 6 say about curation.

---

## Opening: "Two pages that pass every rule: which one is worth training on?" (with the two-pages figure)

1. **LOST AT:** None. One sentence reads awkwardly: "the other stages leave (WET text skips extraction) 208,398 pages". The parenthesis interrupts the clause, but the meaning comes through (main line).
2. **UNEXPLAINED:** "rank 1,515 of 208,398: kept" in the figure is clear once the caption says the top 10% is ranks 1 to 20,840. "WARC 68" and "WARC 9" are the file indexes from lesson 1, so they are known. Nothing else.
3. **EXPLAIN BACK:** After stages 1 to 6 on WET text, the pool keeps 208,398 pages (294.0M sparrow tokens). The rules judge the form of a text, not whether it is worth learning from, so a definition page and an empty cashback page both pass. The seventh stage asks a model to score every page and keeps the top 10%. On WET text, sparrow trained on that top 10% did worse on held-out text than sparrow trained on the same number of random tokens from the same pages. The lesson builds a classifier, opens it, and tests why it lost.
4. **QUESTIONS:**
   - "the pipeline keeps the 10% of pages with the highest scores": why 10%? (Section 5 answers part of this.)
   - "scored worse on held-out text than sparrow trained on the same number of tokens picked at random": worse on every measure, or only on held-out text?
   - Is the classifier's "model" a language model like sparrow, or something else?
5. **MISCONCEPTION:** That the quality stage is a broken step of the course's own pipeline, rather than a published method (DCLM's) that failed under these particular conditions.
6. **FOLLOW:** 5

## 1. Quality classifier: how can a model score "good text"?

1. **LOST AT:** "0.00001 for the cashback page (the smallest value the classifier prints; its exact score is 0.0000003)" (main line, minor). Why would a classifier print a floor? The reader has to guess that fastText clamps the probabilities it prints, and that the ranking uses the exact score.
2. **UNEXPLAINED:** "the smallest value the classifier prints"; "DataComp" (the name is expanded but never explained; harmless); "Table 4 (PageRank, semantic deduplication, an embedding classifier, AskLLM, perplexity and others)", which is in an aside and lists names only (semantic deduplication was named in lesson 6's terms; the rest are new); "DCLM's pool" (what it was built from is half said: "text extracted from HTML that had already passed rule filters like ours").
3. **EXPLAIN BACK:** A quality classifier is trained to separate example texts of what you want (positives, labelled hq) from random pages of the pool you filter (negatives, labelled cc). No person labels a page: each example's label is its pile. The score is P(hq | x) = σ(logit(x)). Pages are sorted by score and the top 10% kept. DCLM's classifier uses about 200,000 positives (OH-2.5 chat questions with answers, plus ELI5 answers) and about 200,000 random pages of DCLM's pool. It scores the definition page 0.636 (rank 1,515) and the cashback page almost 0 (rank 178,856). It finds text that looks like its positives, not good writing. At DCLM's 1B size this filter scored 30.2 Core against 27.5 with no model filter, the best filter DCLM compared. I could not explain from the page why the printed minimum is 0.00001.
4. **QUESTIONS:**
   - "Its positives are about 200,000 texts of two kinds: questions with answers written to train chat assistants ... and answers from Reddit's ... forum": why would chat-assistant answers be the target for pretraining text? (Section 4 shows they won, not why.)
   - "Some negatives are good pages, so the labels are noisy by design" (aside): how many good pages can the negatives hold before the classifier stops working?
   - "the best of the filters it compared in Table 4": by how much did it beat the second best? Is the margin outside DCLM's own noise?
5. **MISCONCEPTION:** That P(hq) is the probability a page is good. Section 5 corrects this, but here 0.636 reads like "64% good".
6. **FOLLOW:** 5

## 2. fastText: how does a linear model read a page?

1. **LOST AT:** "A word's row of 100 numbers times (hq row minus cc row) gives one number" (main line, step 3). "hq row" and "cc row" appear here for the first time. The definition said only "one linear layer turns the average into a score", and "the two output rows" is named only in the next sentence. "times" means a dot product, which the reader must infer. An ML engineer can reconstruct it, but has to stop to do so.
2. **UNEXPLAINED:**
   - "an end mark </s>": why fastText adds it, and that it is one per line.
   - "hq row", "cc row" (before "the two output rows").
   - "times" as a dot product.
   - Whether word pairs that contain an out-of-vocabulary word are still counted. All 158 pairs are counted, so they seem to be, but the page does not say so.
   - Figure caption: "its own vote plus half of each word pair's it is in; step 3 on the left". Pairs are step 4, not step 3.
   - "the softmax equals the sigmoid of the difference of the two outputs" is stated without the line of algebra, which is fine for this reader.
   - "dclm_oh_eli5.bin" against the "mlfoundations/fasttext-oh-eli5" of section 1's sources: the same file, but the page does not say so.
3. **EXPLAIN BACK:** How the score is calculated:
   1. Join the page's lines with spaces and cut it at spaces into words, with no lowercasing and punctuation kept. Add an end mark (159 words).
   2. Keep each word found in the 3,777,339-word vocabulary (155). Hash each neighbouring word pair into one of 2,000,000 buckets (158 pairs).
   3. Each kept word and each pair's bucket has a learned row of 100 numbers.
   4. A feature's push is its row dotted with (w_hq − w_cc), the difference of the two output rows.
   5. logit = the mean of the pushes over N = 313 features ((−916.91 + 1,092.05) / 313 = 0.560).
   6. P(hq) = σ(logit) = 0.636, compared with the pool's cut 0.0146.

   Nothing is discarded except out-of-vocabulary words. Because the score is a mean, length gives no credit by itself. The end mark weighs more on short pages. The pushes add exactly to the logit (checked to 0.000014 on 2,000 pages). Scoring costs about 2.2 ms per page on one CPU core. I could not write whether pairs that contain unknown words are kept, or why the end mark exists.
4. **QUESTIONS:**
   - "The strongest: the dash in the title, '–', at −479.8": one word's push is half the size of the whole word total. Can a single character flip a page's verdict?
   - "the bucket's row pushes the same way": since unrelated pairs share a bucket (aside), how much of a page's score is collision noise?
   - "Nothing is lowercased and punctuation stays attached": was this DCLM's choice or fastText's default, and would lowercasing change which pages are kept?
5. **MISCONCEPTION:** That the pushes in the hundreds are probabilities or log-odds of the page. They only become the logit after dividing by N.
6. **FOLLOW:** 4

## 3. Training one on our pages

1. **LOST AT:** None.
2. **UNEXPLAINED:**
   - "system turns" (a reader who has used chat models will guess).
   - "minCount=1, loss="softmax"" in the code; minor.
   - "a 2.0 GB file" against DCLM's 2.4 GB; minor.
   - The overlap measure "of the pages either one puts in its top 10%, 33% are in both" is lesson 6's Jaccard similarity on page sets, but the page does not say so.
   - "two random picks would share about 5%, section 4" is a forward reference for the calculation.
3. **EXPLAIN BACK:** The training run:
   1. Draw 100,000 positives (half OH-2.5 user and assistant turns, half ELI5 question and answer pairs), labelled hq.
   2. Split the 208,398 pool pages at random into two halves. Take 100,000 pages of one half as negatives, labelled cc.
   3. Write one line per example and shuffle the lines.
   4. Train fastText with DCLM's settings (dim 100, lr 0.05, 5 epochs, word pairs, 2M buckets). This takes 43 seconds on 6 threads.
   5. Score every page of the other half.
   6. Swap the halves and repeat.
   7. Rank all pages together, which works because each half has 10.0% of its pages in the joint top 10%.

   The halves exist because a model that saw a page as a negative scores it low from memory (cross-fitting). Ours agrees with DCLM's only in part: Spearman 0.78, and 33% overlap of the top-10% sets, against about 5% by chance. Both piles differ, most visibly in the system turns.
4. **QUESTIONS:**
   - "each half has 10.0% of its pages in the joint top 10%": is equal shares enough to show the two classifiers' scores share a scale, or could they still be scaled differently at the top?
   - "probably behind DCLM's top features 'an AI', 'You are' and 'assistant.'": if one boilerplate prompt line dominates a classifier, should positives be cleaned like the pool is?
   - "100,000 pages of one half": why not all 104k? Does the 50/50 balance matter?
5. **MISCONCEPTION:** That "ours" is a replica of DCLM's classifier, so the two are interchangeable in later sections.
6. **FOLLOW:** 5

## 4. Positives: who decides what "good" means?

1. **LOST AT:** None.
2. **UNEXPLAINED:**
   - "GPT-3's mix (Wikipedia, OpenWebText2 and books)": enough, and it is in an aside.
   - "the November 2023 dump" and "41 files": clear enough.
   - In the aside, "(... at 1B the filter itself was worth 2.7 points, section 1)" sets a 7B gap beside a 1B gap without saying that the scales differ.
   - Chart: the page counts per kind of site sit in the caption, so it is fine.
3. **EXPLAIN BACK:** The positives are the classifier's whole definition of good text. In DCLM's 7B test with everything else fixed, OH-2.5 + ELI5 positives scored 41.0 Core and Wikipedia 35.7 (best and worst 6.3 apart). On our pages, a classifier with Wikipedia positives and the same negatives has a rank correlation of 0.57 with ours and shares 25% of its top-10% picks (chance: 1 / 19, about 5%). It shares 12% with DCLM's. It keeps .gov and .edu pages far more often and .io pages less often. Good-looking positives are not the same as positives whose look-alikes train a good model, and only training can tell.
4. **QUESTIONS:**
   - "in DCLM's test it was one of the worst positives at 7B": why? The page gives the result, not the reason. Is it because few web pages look like Wikipedia, so its look-alikes are a narrow or odd set?
   - "What makes positives good is what their look-alikes teach a model, which only training measures (section 7)": does section 7 measure this for the Wikipedia classifier? (Only section 8 does.)
   - "Olmo 3 ... widened the positives": did wider positives help, and by how much?
5. **MISCONCEPTION:** That OH-2.5 + ELI5 is simply "the best positives". It won at 7B on Core and is not shown to win for sparrow (section 8: no classifier wins on C4).
6. **FOLLOW:** 5

## 5. Keep rate: where do we cut?

1. **LOST AT:** None.
2. **UNEXPLAINED:**
   - "96 Common Crawl snapshots" (snapshot = crawl, inferable).
   - In the Olmo aside, "drops the bottom of each topic": how pages get topics is not said.
   - The log-scale figure is explained in its caption, so it is fine.
3. **EXPLAIN BACK:** The keep rate is the share of the pool kept. The cut is the score of the last page kept, read off the pool's own sorted scores. A fixed 0.5 is meaningless: the classifier was trained on a 50/50 mix, and only 1% of our pages reach 0.5. DCLM's published cut 0.018112 keeps 9.0% of our WET pages and 22% of one extracted file, partly because WET menu words push toward cc. Kept pages are long (median 1,500 tokens against 839), so the top 10% of pages hold 18.2% of the tokens, and recipes are compared at matched tokens. At 7B, 10% beat 15% and 20%, but a strict cut at scale forces repetition.
4. **QUESTIONS:**
   - "The pages a classifier likes are long": why, if the score is a mean that gives no credit for length (section 2)?
   - "stricter was better": why? And at what point does the repetition a strict cut forces start to hurt?
   - Does the keep rate need retuning for each pool, or is "top 10%" itself also pool-specific?
5. **MISCONCEPTION:** That a page above the cut is probably good. The aside corrects this: at the cut, P(hq) = 1.8%.
6. **FOLLOW:** 5

## 6. Classifier bias: what does a high score really reward?

1. **LOST AT:** "Our kept pages are still long (median 1,366 tokens against the pool's 839, section 5)" (main line). Section 5 gave 1,500 for the kept pages, and 1,366 does not appear there. The reader has to guess that 1,366 is our OH-2.5 + ELI5 classifier's top 10% while 1,500 was DCLM's.
2. **UNEXPLAINED:**
   - "1,366" (see above).
   - "at least 200 times in training": why 200 (presumably rare words have noisy pushes)?
   - "U+2014" (Unicode code point; fine for this reader).
   - "the keep set" in the spelling test: which cut, and on which pool? FineWeb pages are scored against which threshold?
   - "ROC-AUC" and "R²" are explained or known; fine.
   - In an aside, "WebOrganizer": how its topics and formats are assigned is not said.
3. **EXPLAIN BACK:** Classifier bias is whatever a classifier rewards beyond intended content, and it comes from any difference between the piles. Since every push can be read, the strongest are listed:
   - DCLM's rewards chat-answer shape (code fences, "Why", "Answer:", "Additionally,") and punishes page furniture, typographic dashes and ellipses, and years.
   - Ours rewards the end mark, a length signal that favours short pages, and punishes WET clutter ("©", "2024", "Skip", "Home"). It even splits straight from curly apostrophes.
   - The Wikipedia classifier rewards encyclopedia style and punishes "you" and "we".

   DCLM's keeps .uk, .au and .nz pages at about half the .com rate. Spelling explains only a small part (+0.065 logit). A Q&A-shaped business page ranks 641st. In DCLM's human study, agreement with people did not predict which filter trained the best model.
4. **QUESTIONS:**
   - "keeps 10.0% of .com pages but 5.8% of .uk ... That is a disparity; its causes, beyond spelling, we did not separate": what are the candidates, and does it matter for the model trained?
   - "punishes ... years such as 2012 and 2017": can one remove such biases (strip years, normalise dashes before scoring), and does that change what trains well?
   - "Its strongest positive feature is the end mark </s> (+964.2)": if the strongest feature favours short pages, why are the kept pages long? Is it because long pages have more answer-like words?
5. **MISCONCEPTION:** That the biases are bugs of DCLM's classifier specifically. The page shows that every classifier learns its own piles' differences, ours included.
6. **FOLLOW:** 4

## 7. Random control: did the quality stage help sparrow?

1. **LOST AT:** None.
2. **UNEXPLAINED:**
   - "0.092" in the text against 1.530 − 1.439 = 0.091 in the table (rounding; harmless but noticeable).
   - "the four seeds do not overlap" (inferable).
   - In the aside, "23 times larger ... 180 times longer" works out from the Sources (1.4B, 28.8B), not from the aside itself.
3. **EXPLAIN BACK:** A random control is a recipe of the same tokens drawn at random from the same pages the filter chose from. The quality pick (53.6M tokens) is read 2.985 times in 160M tokens. The control (38,260 random pages, same tokens) repeats as often, so only the choice of pages differs. The verdict is calculated like this: take the gap between the two recipes' means over two seeds. Divide it by the pooled spread, the square root of the mean of the two recipes' squared seed spreads, never below the FineWeb three-seed floor. Under 3 is "cannot tell". Results: worse on C4 (8.0 spreads), worse on Wikipedia (7.2) and FineWeb-Edu (3.4), better on ARC-Easy (3.6), cannot tell on HellaSwag, PIQA and SciQ. The control equals all pages read 0.54 times (1.439 against 1.438), so repetition alone does not explain the loss.
4. **QUESTIONS:**
   - "better on ARC-Easy ... HellaSwag, ARC-Easy and PIQA sit close to chance at sparrow's size": does a "better" verdict close to chance mean anything about knowledge?
   - "Both the quality pick and its control repeat 2.985 times, so repetition alone cannot explain the gap": lesson 3 found repetition cost a lot (5.1 epochs against 2.9). Why does 2.985 epochs cost random pages nothing here?
   - "It is also worse on both contrast sets, even educational FineWeb-Edu": if it loses on every kind of held-out text, what is it good at?
5. **MISCONCEPTION:** That quality classifiers do not work. The page shows only that this one did not help this small model on WET text, against a random control.
6. **FOLLOW:** 5

## 8. Why did the quality pick lose?

1. **LOST AT:** In the table's last row, "trained by the world after the extraction ends (lesson 3); not in yet" (main line). Lesson 3 is already taught, so which extraction is still running? The page says only later, in a gloss, that "the world" is the course's running pipeline, and never that its full-pool extraction is unfinished. A second stop: "our two picks cannot be told apart (1.0 spreads, no floor)". The page has said spreads are never taken below the floor, and does not say that this new set has no FineWeb floor to use.
2. **UNEXPLAINED:**
   - "the world" (glossed late).
   - "no floor".
   - "2.0 floor spreads".
   - "(src/lesson_plan.md)".
   - "Table 33", "412M weights" and "7 times smaller and 50 times shorter": the 412M run's token count is never given, so "50 times shorter" cannot be checked.
   - "the 30% pair is also read 1.08 times": the token count of a 30% pick is not stated here; it is inferable from section 5's 50.4%.
   - "explanation 3 fits it": ambiguous, whether the cut explanation fits a narrow pick or the 30% result fits.
   - Whether the "Ours" picks were cut at 10% of pages or matched to 53.6M tokens: the footnote answers it, but after the table.
   - Why the 10% control and DCLM's top 10% were "not measured" on the positives-like set.
3. **EXPLAIN BACK:** Six explanations are listed, and each is tested by one run at 160M tokens. Positives: both of our classifiers' picks also lose to the control on C4 (OH-2.5 + ELI5 by 3.2, Wikipedia by 6.1), so changing the positives is not the fix. Evaluation text: on a set like DCLM's positives, the two picks cannot be told apart and the 30% pair ties, but the 10% pair was not measured, so the test is weak. Cut and repetition: top 30% against random 30% loses only 0.022 on one seed, but it is also read 1.08 times, not 2.985, so the two are tangled. Extracted text: pending. sparrow's size: DCLM saw gains from 412M up, and the course cannot test smaller-to-larger. I could not write why the extracted-text pair is still pending, or why the positives-like set has no floor.
4. **QUESTIONS:**
   - "The evaluation text: the pick helps only on text shaped like its positives, which C4 is not": section 7 showed the pick also loses on Wikipedia and FineWeb-Edu. Does that already count against explanation 2? The verdict does not use it.
   - "a narrow pick (pages so alike that each repeat teaches less) suffering more from repeats is not ruled out": could the course measure narrowness directly, for example with lesson 6's shingles or Jaccard within the pick?
   - "1, positives: ruled out as the fix here": if every classifier's pick loses on C4, is the problem the method (picking the top by any classifier) rather than any one classifier? What would rule that in?
5. **MISCONCEPTION:** That explanation 6 (size) is the answer because DCLM saw gains at 1B. The page leaves it untested, and 3 and 4 are equally open.
6. **FOLLOW:** 3

## Summary for later

Consistent with the sections, with one tension: the table says ours rewards "short texts", while the text says kept pages are long. That repeats section 6's unresolved length puzzle.

---

## End

**Three places most likely to make a newcomer give up:**
1. **Section 8's table and verdicts.** It mixes 10% and 30% pairs, token-matched "top pages" rows, gaps in spreads, "floor spreads", "no floor", one-seed rows with no verdict, a pending row tied to an extraction the reader thought was finished (lesson 3), and an evaluation column measured for only some rows. The reader has to hold six explanations and map each to a row while the verdict list sits at the end.
2. **Section 2, step 3, the push.** "hq row minus cc row" comes before the output rows are named, and softmax-to-sigmoid plus no bias is compressed into one sentence. Pushes in the hundreds (−479.8) beside a logit of 0.560 can look wrong until step 5.
3. **The length puzzle across sections 2, 5 and 6.** The score gives no credit for length, yet kept pages are long (1,500). Then ours' strongest feature favours short pages, yet its kept pages are long too (1,366, misattributed to section 5). The reader cannot settle whether classifiers prefer long or short pages.

**Single change that would help most:** In section 8, put each explanation directly above its own row or rows, with its verdict in the same place, instead of a list, then a table, then paragraphs, then verdicts. In that rewrite:
- Say plainly that the world's extraction of all 200 files is still running.
- Say that the positives-like set has no FineWeb floor, so its spreads are raw.
- Say whether the losses on the Wikipedia and FineWeb-Edu contrast sets already weigh against explanation 2.
