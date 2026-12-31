# Cold read, lesson 7 (text_v6): Quality classifiers

Reader: ML engineer, knows only lessons 0 to 6 summaries plus general ML.

---

## Opening: "Two pages that pass every rule: which one is worth training on?"

1. **LOST AT:** None. The figure shows "The first pipeline's classifier: 0.636, rank 1,515 of 208,398: kept" before any classifier is explained, but the caption says the score comes from section 1, so a reader can wait.
2. **UNEXPLAINED:** "0.636" and "0.00001" as scores (only explained in section 1); "Logistic regression is assumed" is fine for this reader.
3. **EXPLAIN BACK:** After lessons 3 to 6, the WET pipeline keeps 208,398 pages (294.0M sparrow tokens). Some of them are useful (a definition of "linear") and some are not (a cashback shop page), but the rules only test the form of text, so they cannot tell them apart. The seventh stage uses a quality classifier that scores every page and keeps the top 10%. On WET text, sparrow trained on that top 10% did worse on held-out text than sparrow trained on the same number of random tokens from the same pages. The lesson builds a classifier, opens it up, and tests why it lost.
4. **QUESTIONS:**
   - "the rules cannot, because they test the form of a text ... not whether it is worth learning from": could a classifier not also end up testing form? (Answered later, in section 6.)
   - "scored worse on held-out text than sparrow trained on the same number of tokens picked at random": worse on which held-out text, and by how much compared with seed noise? (Answered in section 7.)
5. **MISCONCEPTION:** That "quality classifier" means something that judges whether a page is correct or educational, the way a human reader would.
6. **FOLLOW: 5**

---

## 1. Quality classifier: how can a model score "good text"?

1. **LOST AT:** In the main line (the "At scale" box is not marked as closed): "the best of the filters it compared in Table 4 (PageRank, semantic deduplication, an embedding classifier, AskLLM, perplexity and others ...)". PageRank, "embedding classifier", AskLLM and "perplexity" as filters are never explained; AskLLM is explained only in a section 6 aside. It is a list, so a reader can skim it, but the box claims "the best" over things the reader cannot picture.
2. **UNEXPLAINED:** "PageRank", "an embedding classifier", "AskLLM", "perplexity" (as a filter); "the classifier's library adds 0.00001 to each probability it prints" (no reason given); "OpenHermes 2.5 collection" (said to be "written to train chat assistants", but not who wrote it; the section 3 Sources say GPT-4); "DCLM's own pool" (what it was made of beyond "passed rule filters like ours").
3. **EXPLAIN BACK:** A quality classifier is trained to tell positives (example texts of the kind you want) from negatives (random pages of the pool you are filtering). Its score for a page is P(hq | x) = σ(logit(x)), the estimated probability that the page belongs with the positives. The pipeline sorts the pages by score and keeps the top 10%. DCLM's classifier uses about 200,000 positives (OH-2.5 instruction data and ELI5 answers) against about 200,000 random pages from DCLM's pool. On our pool most scores are tiny (median 0.00015), and the top 10% starts at 0.0146. It finds text that looks like its positives, not "good writing". I could not write how logit(x) is computed from this section; it is deferred to section 2.
4. **QUESTIONS:**
   - "Its negatives are about 200,000 random pages from DCLM's own pool": is a classifier trained against DCLM's pool still valid on our WET pool, which looks different? (Partly answered in sections 3 and 5.)
   - "the scores are tiny for most pages (median 0.00015)": if it was trained on 50/50 piles, why do most pages score so far below 0.5? (Answered in section 5.)
   - "this filter gave a Core score ... of 30.2, against 27.5": is 2.7 Core points large compared with the noise of Core? No spread is given.
5. **MISCONCEPTION:** That P(hq) is the probability that a page is high quality, so 0.636 means "64% likely good". (Section 5's check-yourself box corrects this.)
6. **FOLLOW: 4**

---

## 2. fastText: how does a linear model read a page?

1. **LOST AT:** In the main line: "Because the score is a mean, repeating the same words earns nothing". This seems to contradict step 4 just above it: "such as" pushes +209.6 "each of its three times", so repeating a strong word does raise its share of the mean. The sentence is true only for repeating the whole page (or all words equally). A reader has to stop and work out which meaning is intended.
2. **UNEXPLAINED:** How the rows and output rows are learned (what loss, what optimiser): "The rows and the two output rows are all learned in training" (section 3 gives a learning rate and passes, but never the objective); "a typographic dash" against a hyphen (understandable); "fastText adds no bias term" (stated but not why, or whether that matters); "Advanced, A1" (not visible to the reader); whether a word pair is hashed when one of its words is out of the vocabulary (implied by "– Dilettante's", never stated).
3. **EXPLAIN BACK:** Algorithm, for one page:
   1. Join the page's lines with spaces, cut at spaces into words (case and punctuation kept), and add the end mark </s>: 159 words for the definition page.
   2. Look each word up in the vocabulary (3,777,339 words). Each word found has a stored row of 100 numbers. Words not found (4 here) are dropped as words.
   3. Hash each pair of neighbouring words (158 pairs) to one of 2,000,000 buckets. Each bucket has a stored row of 100 numbers.
   4. Average all N rows (155 + 158 = 313) into the page vector, then multiply it by (w_hq − w_cc) to get the logit. Equivalently, each feature's push is row · (w_hq − w_cc), and the logit is the sum of pushes divided by N: (−916.91 + 1,092.05) / 313 = 0.560.
   5. P(hq) = σ(logit) = 0.636. Keep the page if this is above the pool's top-10% cut (0.0146).

   Nothing is stored per page except the final score. The pushes are readable, so you can see which words vote for which side. I could not write how the rows are trained.
4. **QUESTIONS:**
   - "fastText: a library for linear text classifiers": is this the same fastText as lesson 4's language identifier lid.176, which averaged "character pieces"? This classifier uses only words and word pairs: why no character pieces here?
   - "The strongest: the dash in the title, "–", at −479.8": a single word pushing about −480 when the logit is 0.56: how is a page with one dash not ruined by it? (The division by 313 answers this, but the page never says so outright.)
   - "unrelated pairs sharing a bucket and therefore a row" (aside): how much do collisions hurt the classifier's decisions?
5. **MISCONCEPTION:** That pushes of several hundred mean single words decide the score. In fact every push is divided by N, and only the balance across hundreds of features matters. A second one: "repeating words earns nothing" taken literally.
6. **FOLLOW: 4**

---

## 3. Training one on our pages

1. **LOST AT:** None in the main line. A slight stumble on "without the system turns DCLM's copy kept": "system turns" is only defined later in the same section ("the instruction a chat assistant gets before the conversation").
2. **UNEXPLAINED:** "system turns" (at first use); whether the second classifier (after "Swap the halves") uses the same 100,000 positives or new ones; why only 100,000 of the half's 103,941 or 104,457 pages are used as negatives; "two random picks would share about 5%; section 4 derives it" (a forward reference); "DCLM's top features "an AI", "You are" and "assistant."" (top features not shown until section 6); "minCount=1, loss="softmax"" in the closed code aside.
3. **EXPLAIN BACK:** We trained our own classifier with DCLM's recipe. Positives: 100,000 texts, half OH-2.5 conversations and half ELI5 question-answer pairs, labelled hq. Negatives: 100,000 pages from one random half of our 208,398 pages, labelled cc. Training ran with DCLM's settings (rows of 100 numbers, learning rate 0.05, 5 passes, word pairs, 2,000,000 buckets) and took about 43 seconds. Each classifier scores only the half it did not train on, then the halves swap, so no page is scored by a model that saw it as a negative (cross-fitting). All pages are then ranked together. Ours agrees only in part with DCLM's: rank correlation 0.78, and 33% of the pages either one keeps are kept by both (random picks would give about 5%).
4. **QUESTIONS:**
   - "One ranking works because both classifiers have the same settings and the same kind of data, so their scores share a scale": is "each half has 10.0% of its pages in the joint top 10%" enough evidence that the scales match, or only consistent with it?
   - "Both piles differ: our negatives are WET pages, DCLM's extracted pages": which difference causes most of the disagreement, the negatives or the missing system turns? (Not separated.)
   - "rank correlation ... of 0.78, and ... 33% are in both": how can a 0.78 correlation go with only a third of the top picks shared? (The page never explains that the bulk of near-zero scores drives the correlation while the top 10% is a thin tail.)
5. **MISCONCEPTION:** That a 0.78 rank correlation means the two classifiers mostly keep the same pages.
6. **FOLLOW: 4**

---

## 4. Positives: who decides what "good" means?

1. **LOST AT:** None. The DCLM 7B numbers sit in a closed "predict" box, but the main line repeats the key fact ("in DCLM's test it was one of the worst positives at 7B"), so the main line stands without it.
2. **UNEXPLAINED:** "GPT-3's mix"; "OpenWebText2" (defined only inside the aside); the noise of a 7B Core score (is 6.3 points well beyond chance?); in the chart caption, why ".io" is "mostly software".
3. **EXPLAIN BACK:** Positives are the classifier's whole definition of good text. In DCLM's 7B test, with only the positives changed, OH-2.5 + ELI5 scored 41.0 Core and Wikipedia 35.7. We trained a second classifier with Wikipedia articles as positives and the same negatives. Its scores have a rank correlation of 0.57 with our OH-2.5 + ELI5 classifier, and only 25% of the pages either one keeps are kept by both, against about 5% for two random 10% picks: 0.1 × 0.1 = 1% in both, out of 19% in either. The two keep different kinds of site: the Wikipedia classifier keeps many more .gov and .edu pages, and DCLM's keeps more .io pages. Only training a model shows which positives are good.
4. **QUESTIONS:**
   - "It is good text, and in DCLM's test it was one of the worst positives at 7B": why? The page gives no reason, not even a guess (for example, that encyclopedia look-alikes on the web are rare, or narrow).
   - "OH-2.5 is GPT-4-generated text" (section 3 Sources): does choosing a model's text as the definition of good push the data toward model-written pages?
   - "the Wikipedia classifier keeps 28% of the 932 .gov pages": with fewer than 1,000 pages per domain, how noisy are these shares?
5. **MISCONCEPTION:** "Wikipedia makes bad positives" as a general rule, or "instruction data is the best text", rather than "what is best is decided by training, for this setup".
6. **FOLLOW: 5**

---

## 5. Keep rate: where do we cut?

1. **LOST AT:** In the main line: "DCLM's 10% was of its own extracted pool; on extracted text, more of our pages clear the same cut (22%) than on WET text (9.0%)." If DCLM's cut kept 10% of DCLM's own extracted, rule-filtered pool, why does it keep 22% of our extracted, FineWeb-filtered file? The page says only that "these pools differ" and "Other differences between the pools are not separated". The reader is left holding three numbers (10%, 22%, 9.0%) and only one of the two gaps explained (the WET menus).
2. **UNEXPLAINED:** How "filtered FineWeb's way" differs from DCLM's rule filters (it is the source of the 22%); "kept in Advanced" (not visible); "WebOrganizer's topic classifier" (closed aside); "drops the bottom of each topic (40% in its example)" (the bottom by what score?).
3. **EXPLAIN BACK:** The keep rate is the share of the pool a filter keeps. The cut is the score of the last page kept, read off the sorted scores of the pool being filtered. A fixed score such as 0.5 means little, because the classifier was trained on a 50/50 mix: on our pages only 1% reach 0.5. DCLM's published cut 0.018112 keeps 9.0% of our WET pages and 22% of one extracted file. So the same score keeps different shares of different pools, and the cut has to be computed per pool (0.0146 for our top 10%). The kept pages are long (median 1,500 tokens against 839), so the top 10% of pages holds 18.2% of the tokens (53.6M of 294.0M).
4. **QUESTIONS:**
   - "On one WARC file ... it kept 22%": why more than DCLM's own 10% on similar, extracted text? Is our crawl simply better, or is FineWeb's filtering stricter, so that fewer low scorers are left?
   - "DCLM's 7B tests kept the top 10%, 15% and 20% ... stricter was better" (aside): stricter at what repetition? Did the 10% runs repeat their data, as sparrow does?
   - "when this lesson compares recipes, it matches tokens": does matching tokens instead of pages change which recipe looks better?
5. **MISCONCEPTION:** That DCLM's cut 0.018112 is a universal quality threshold that can be reused on any pool.
6. **FOLLOW: 4**

---

## 6. Classifier bias: what does a high score really reward?

1. **LOST AT:** In the main line: "Its strongest positive feature is the end mark </s> (+964.2), and our positives are shorter than our pool's pages." The "and" carries the whole reason, and a reader has to reconstruct it: every text has exactly one </s>, it weighs 1/N, so it weighs more on short texts, so a positive push on it separates short positives from long pool pages. A second stumble at the length table: "Clutter words per 1,000 words" is used before "clutter" is pinned down; only (a) afterwards suggests it means "©", "Copyright", "Skip", "Home", and even then it is not clear that this is the exact list counted.
2. **UNEXPLAINED:** "Clutter words" (exact list); "6.4 to 2.0" and "6.1 to 7.6%" (two merged bands, no split given); "moved only 13 into the keep set": 13 out of how many unkept pages, and kept by which cut on FineWeb pages?; "(the earlier version, Advanced)"; in the aside, "with fastText variants other than section 1's Table 4 run at 30.2" (hard to parse) and "R² below 0.3 for the two tasks DCLM reports it on"; "FineWeb-Edu's ... (taught by a language model's grades, lesson 8)" (deferred, fine).
3. **EXPLAIN BACK:** Classifier bias is whatever the classifier rewards or punishes beyond the intended content, and it comes from every difference between positives and negatives. Because pushes can be read, we can list the strongest ones. DCLM's rewards chat-answer shape (code blocks, "Why", "Answer:", "assistant.") and punishes page furniture, typographic punctuation and years. Ours punishes WET clutter ("©", "Skip", "Home") and rewards the end mark. Length matters because the score is a mean: pushes that occur a fixed number of times per page fade as N grows. Clutter fading may help long pages (kept at 28.4%), and the end mark may help short ones. It also splits "it's" by apostrophe type, keeps .uk, .au and .nz pages at about half the rate of .com, and ranks a consulting firm's Q&A page 641st. People's agreement with a filter does not predict which filter trains the best model.
4. **QUESTIONS:**
   - "Its strongest positive feature is the end mark </s> (+964.2), and our positives are shorter than our pool's pages": is the classifier then partly a length detector? Would cutting positives and negatives to the same length remove this bias?
   - "That is a disparity, with causes we did not separate; spelling is a small part": what else could it be (topics, the sites' templates, years)? And does it matter for the model, or only for fairness?
   - "a page shaped like questions with answers scores near the top, whatever it is about": could a spammer game this cheaply by formatting pages as Q&A?
5. **MISCONCEPTION:** That a long page is kept because it has more good content, when the page says long pages may be kept partly because clutter is diluted.
6. **FOLLOW: 3**

---

## 7. Random control: did the quality stage help sparrow?

1. **LOST AT:** None. The spread rules are dense but match lesson 2.
2. **UNEXPLAINED:** How one recipe's seed spread is computed from only two seeds (the standard deviation of two numbers, with which denominator?); why PIQA's and SciQ's spreads (0.0060, 0.0164) are above their floors while the others sit at the floor (implied, the seeds disagreed more, never said); "the four seeds do not overlap" (which four: two per recipe, presumably).
3. **EXPLAIN BACK:** A random control is a recipe of the same token count drawn at random from the same pages the filter chose from. It isolates the choice of pages: the top 10% (53.6M tokens) is read 2.985 times in 160M tokens, and so is its control (38,260 random pages), while all pages are read 0.54 times. Each recipe was trained with two seeds. The gap in spreads is (mean difference) / (pooled spread), where the pooled spread is the root mean square of the two recipes' seed spreads, never below FineWeb's three-seed floor (C4 0.0114); under 3 is "cannot tell". Result: the quality pick is worse on C4 (0.092 bits per byte, 8.0 spreads), worse on both contrast sets, better on ARC-Easy (3.6), and "cannot tell" on the other three tests. The control and all pages cannot be told apart, so repetition alone does not explain the loss.
4. **QUESTIONS:**
   - "bits per byte on the C4 reference set (bits sparrow needs per byte of held-out web text)": C4 is cleaned web text, like a random pick of our pages, so is a random control favoured on C4 by construction (lesson 2: "each reference set rewards text like itself")? Section 8 tests text like the positives, not this.
   - "better on ARC-Easy, the other three cannot tell": if the pick helps a science test while hurting web text, is it trading general ability for one kind of knowledge?
   - "a narrow pick ... suffering more from repeats is not ruled out": could a top-10% pick read only once be tested (a smaller sparrow run, or fewer tokens) to separate these?
5. **MISCONCEPTION:** That quality classifiers are harmful in general. The page shows a loss on WET text, at 60M weights, on held-out web text.
6. **FOLLOW: 4**

---

## 8. Why did the quality pick lose?

1. **LOST AT:** In the main line: "DCLM's classifier may have seen some of these texts." DCLM's pick is not in the table this sentence follows: the table has the control and our two picks only. The reader cannot tell why DCLM's classifier is mentioned, or why its pick was not measured on this set. A second stumble: "4,538 held-out OH-2.5 and ELI5 texts" is the same number as section 4's overlap ("shares 12% (4,538 of 37,142)"), which looks like a copying error even if it is a coincidence. A third: the section 7 "So far" promises "Next: what did cause it?", but the section ends with six verdicts and no cause.
2. **UNEXPLAINED:** "held-out" in "4,538 held-out OH-2.5 and ELI5 texts" (held out from our classifiers' training positives, presumably); "(seeds far apart)" and how the 3.2 spread was computed (not at the floor; implied from section 7's rule); "RefinedWeb" (known only as a name from lesson 4); "DCLM-Baseline beats RefinedWeb" (whole pipelines, not the filter alone?); "Advanced, A3" (not visible); the 10.7 spreads computed with "no floor", although section 7 said the floor exists because "two seeds can agree by chance".
3. **EXPLAIN BACK:** Six explanations for the loss were each tested by changing one thing at 160M tokens, against the 10% random control (C4 1.439).
   1. Positives: both our classifiers' picks also lose (Wikipedia 6.1 spreads, OH-2.5 + ELI5 3.2), so changing the positives does not fix it.
   2. Evaluation text: on a held-out set like the positives, neither pick beats random pages, so this is not supported.
   3. Cut: DCLM's top 30% loses by only 0.022 (one seed), but it is also read 1.08 times instead of 2.985, so cut and repetition are tangled.
   4. Repetition: the control repeats as much and does not lose, but a narrow pick may suffer more from repeats; not ruled out.
   5. Extracted text: pending, waiting for the world's extraction.
   6. sparrow's size: cannot be tested here.

   I could not write what the lesson concludes caused the loss; it does not say.
4. **QUESTIONS:**
   - "Verdict: ruled out as the fix here": only two alternative positives were tried. Would positives that look like C4, or like general web text, fix it? "Ruled out" sounds stronger than two runs show.
   - "This set has no FineWeb seed spread, so its spread is the raw pooled one (no floor)": section 7 said two seeds can agree by chance, so is the "10.7 spreads: worse" for Wikipedia overstated?
   - "DCLM-Baseline beats RefinedWeb even at 412M weights": those datasets differ in more than the classifier, so does this show the filter helps at small sizes?
5. **MISCONCEPTION:** That the loss is explained, or that repetition was ruled out. The page says repetition alone does not explain it, but it stays tangled with the cut.
6. **FOLLOW: 3**

---

## Summary for later

1. **LOST AT:** None.
2. **UNEXPLAINED:** None new. "answer words, long texts; kept less at middle lengths" compresses section 6 fairly.
3. **EXPLAIN BACK:** The lesson's six ideas: a quality classifier separates positives from random pool pages and ranks pages by P(hq); fastText averages word and word-pair rows, so a page's logit is its mean push; positives define "good"; the keep rate is a share, with the cut read off each pool; classifier bias rewards every difference between the piles; a random control of equal tokens is the only fair comparison. On WET text, DCLM's top 10% lost to its control on C4 by 8.0 spreads and won on ARC-Easy by 3.6.
4. **QUESTIONS:**
   - "Whether the quality stage helps on extracted text ... and from what model size it helps on WET text": should the course's pipeline keep stage 7 until then?
   - "Next: lesson 8 ... asks a language model, a model's own surprise or a target set to choose instead": will those be tested against the same random control?
5. **MISCONCEPTION:** That the course has shown quality filtering does not work.
6. **FOLLOW: 5**

---

## End

**The three places most likely to make a newcomer give up:**

1. **Section 8, the six explanations.** The verdicts use six different phrasings ("ruled out as the fix here", "not supported", "not ruled out; tangled", "pending", "cannot be tested"), there are three tables with different seed counts and spread rules (the floor, no floor, one seed), and the sentence "DCLM's classifier may have seen some of these texts" refers to a pick that is not in the table. After the promise "Next: what did cause it?", the section ends without a best reading of the cause.
2. **Section 6, the length block.** "Clutter words" is not pinned down, the bands are merged, and the end mark's +964 is explained only by an "and" ("and our positives are shorter"). The two opposite mechanisms, (a) and (b), are hedged ("consistent with ... not proof", "may be why") and are hard to hold beside a four-column table.
3. **Section 5, the cut across pools.** Three shares (DCLM's 10%, our extracted file's 22%, our WET pages' 9.0%) for one cut, with only the WET gap explained. Section 2's "repeating the same words earns nothing" (contradicted by "such as" counting three times) is a close fourth.

**The single change that would help most:** end section 8 with a short plain paragraph that answers "what did cause it?" as far as the runs allow. For example: "Our best reading: the pick's pages are narrow and read three times, and a looser cut read about once loses much less; the positives and the evaluation text are not the cause; extraction and model size are still open." In the same pass, fix or explain the "DCLM's classifier may have seen some of these texts" sentence (say why DCLM's pick was not measured on that set), and change one of the two 4,538s or say that they are a coincidence.
