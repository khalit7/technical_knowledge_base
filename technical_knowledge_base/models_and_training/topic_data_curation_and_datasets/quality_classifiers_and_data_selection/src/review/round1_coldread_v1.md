# Cold read, lesson 7 (text_v1): Quality classifiers

Reader: ML engineer, knows only lessons 0 to 6's summaries about data curation.

## Opening ("Two pages that pass every rule: which one is worth training on?" plus the two-pages figure)

1. LOST AT: None. Main line clear.
2. UNEXPLAINED: "rank 1,515 of 208,398" and "0.636" (explained later, and the caption points to section 1, so fine); "held-out text" (known from lesson 2 as the reference sets, but the opening does not say which one, C4); "Logistic regression is assumed" (fine for this reader).
3. EXPLAIN BACK: After six stages, the WET pipeline keeps 208,398 pages (294.0M sparrow tokens). Rules test the form of a text, so a useful definition page and an empty cashback page both pass. The seventh stage uses a quality classifier that scores every page and keeps the top 10% (ranks 1 to 20,840). On WET text, sparrow trained on that top 10% did worse on held-out text than sparrow trained on the same number of random tokens from the same pages; the lesson builds a classifier, opens it and tests why it lost.
4. QUESTIONS:
   - "sparrow trained on the classifier's top 10% scored worse on held-out text": worse on which held-out text, and on the tests too?
   - "the pipeline keeps the 10% of pages with the highest scores": why 10%, and 10% of pages or of tokens?
5. MISCONCEPTION: that the surprise means quality classifiers do not work in general (rather than: on WET text, at sparrow's size, on C4).
6. FOLLOW: 5

## 1 Quality classifier: how can a model score "good text"?

1. LOST AT: None in the main line. In "At scale" (not an aside, but a side box): "the best of the seven selection methods in its Table 4": the seven methods are not named, and "Core score" gets only a parenthesis ("an average over 22 tasks") with no idea of its scale (is 2.7 points a lot?).
2. UNEXPLAINED: "Core score ... 30.2, against 27.5" (scale, what counts as a big gap); "seven selection methods"; "DCLM's own pool of crawled pages, which had already passed rule filters like ours" (extracted with what? this matters in section 3, where the difference of negatives is blamed); the figure's "median 0.00015" (fine, read as a number).
3. EXPLAIN BACK: A quality classifier is trained to separate positives (a reference set of text you like, labelled hq) from random pages of the pool you filter (negatives, labelled cc); nobody labels pages by hand. Its score is σ(logit(x)) = P(hq | x), and the pipeline sorts pages by it and keeps the top 10%. The course's classifier is DCLM's: about 200,000 OH-2.5 chat answers and ELI5 Reddit answers against about 200,000 random DCLM pool pages. It finds text like its positives, using any difference between the piles, intended or not. I could write all of this; how logit(x) is computed is deferred to section 2.
4. QUESTIONS:
   - "Its reference set is about 200,000 texts of two kinds: questions with answers written to train chat assistants ... and answers from Reddit's ... ELI5": why would chat answers be the model of good pretraining text, rather than, say, books or Wikipedia? (Answered only in section 4, by result, not by reason.)
   - "Some negatives are good pages, so the labels are noisy by design" (aside): does it matter how many good pages are in the negatives, and what happens if the pool is mostly good?
   - "keep x if score(x) is among the top 10%": why rank rather than threshold at 0.5 (answered in section 5).
5. MISCONCEPTION: reading 0.636 as "63.6% likely to be good text" (the page does warn later, in section 5's check, that it is a probability of looking like the reference pile under a 50/50 mix).
6. FOLLOW: 5

## 2 fastText: how does a linear model read a page?

1. LOST AT (main line): "A word's row of 100 numbers, multiplied by the classifier's direction (the difference of its two output rows, hq minus cc), gives one number". The definition just said "one linear layer turns the average into a score", which a reader pictures as one output; now there are two output rows, and the page never says why their difference is the logit (with two labels a softmax over two outputs equals a sigmoid of their difference) or that there is no bias term (needed for "the pushes add up exactly to the logit"). It also never says that the rows are learned during training (a reader may think they are pretrained embeddings).
2. UNEXPLAINED: "two output rows" / "w_hq, w_cc" (where they come from, why two); no bias term; whether the rows are trained jointly with the output layer; why pushes are in the hundreds (−479.8, +964.2 later) while the logit is 0.56 (only implied by dividing by 313); "</s>" as a word (explained as "an end mark" but not why fastText adds it); in the figure, "its own push plus half of each word pair's it is in" (a colouring convention: fine once read twice); "(the old page, a laptop, October 2026, rough)" in At scale: "the old page" is never introduced; "CS336" (a course name, fine); "Advanced, A1" (a tab the reader may not know exists).
3. EXPLAIN BACK: fastText scores a page in a fixed loop:
   1. Join the page's lines with spaces and cut at spaces into words (case and punctuation kept), add the end mark </s>.
   2. For each word in the vocabulary (3,777,339 words), look up its row of 100 numbers; words not in the vocabulary are dropped.
   3. For each neighbouring pair of words, hash it into one of 2,000,000 buckets and look up that bucket's row.
   4. Average all the rows found (N = words found + pairs; 313 for the definition page).
   5. Multiply by (w_hq − w_cc) to get the logit; equivalently each feature's push = row · (w_hq − w_cc), and logit = mean push.
   6. P(hq) = σ(logit); compare with the pool's top-10% cut (0.0146).
   Nothing is stored per page beyond the score. I could not write from the page why the two output rows are subtracted, or how the rows got their values (training is section 3, but it does not say the rows are trained).
4. QUESTIONS:
   - "Because the score is a mean, length does not count by itself.": then why are the kept pages long (section 5: median 1,500 tokens against 839), and why does </s> favour short pages (section 6)? The words "by itself" hint at this but it is not reconciled here.
   - "the dash in the title, '–', at −479.8": one character outweighs most of the page; does a single typographic choice routinely decide a page's fate? (Section 6 says yes in kind, but the size is startling here.)
   - "With two labels, fastText is logistic regression on hashed word and word-pair counts, squeezed through 100 numbers": is the 100-number bottleneck the same as a low-rank logistic regression, and why does it matter that it is squeezed?
5. MISCONCEPTION: that a word's push is its contribution to the score directly (it is divided by N, so the same word matters far more on a short page); or that out-of-vocabulary words push toward cc (they add nothing).
6. FOLLOW: 4

## 3 Training one on our pages

1. LOST AT (main line): "A quality classifier on our pages takes about a minute to train on a CPU: 200,000 positives, 200,000 random pool pages" (So far box). The list above says 100,000 positives and 100,000 negatives, 200,000 lines in all. The reader has to stop and decide which is right. Also unclear in the list: when the halves are swapped, are the same 100,000 positives reused or new ones drawn?
2. UNEXPLAINED: "minCount=1", "loss=\"softmax\"" (softmax with two labels, see section 2's gap), "epoch=5" called "5 passes" (fine); "2,959,602 words" (the vocabulary size of ours, not said); how the two folds' scores are put on one ranking ("Rank all 208,398 pages by score", although two different classifiers scored the two halves: are their scores comparable?); "33% are in both (10,432 of 31,248)" uses the union as denominator, with no baseline for what a random overlap would be until section 4.
3. EXPLAIN BACK: The loop:
   1. Draw 100,000 positives (half OH-2.5, half ELI5) labelled hq.
   2. Split the 208,398 pages at random into two halves; draw 100,000 pages from one half, labelled cc.
   3. Write one line per example ("__label__hq text" or "__label__cc text"), shuffle the 200,000 lines.
   4. Train fastText with DCLM's settings (dim 100, lr 0.05, 5 passes, word pairs, 2,000,000 buckets).
   5. Score every page of the other half (the classifier never saw them).
   6. Swap halves and repeat; then rank all pages by score and keep from the top.
   The model is kept only to score; training lines are discarded. Ours agrees with DCLM's at Spearman 0.78 and shares 33% of the union of the two top-10%s; the difference is blamed on the negatives (WET against extracted) and the random draw. I could not write whether positives are redrawn for the second fold, or how two classifiers' scores are merged into one ranking.
4. QUESTIONS:
   - "Rank all 208,398 pages by score and keep from the top.": the two halves were scored by two different classifiers; can their raw scores be mixed in one ranking, or should each half keep its own top 10%?
   - "rank correlation ... of 0.78, and of the pages either one puts in its top 10%, 33% are in both": how can the orders agree so well overall and the tops so little? (The tail versus the bulk is not explained.)
   - "a classifier is defined by its training data, not only its recipe": how much of the 0.78 is the negatives and how much the random draw? Would two runs with different seeds agree more than 33%?
5. MISCONCEPTION: that a page scored by a classifier that saw it as a negative would score high (it scores low: the aside says so, but a reader skimming may think memorisation inflates scores).
6. FOLLOW: 4

## 4 Reference set: who decides what "good" means?

1. LOST AT (main line): "with 200,000 English Wikipedia articles as positives (drawn from two of the 41 files of the November 2023 dump, leaving out the 3,000 articles our Wikipedia reference set comes from)". Two stops in one sentence: (a) "every setting of section 3 kept" but section 3 used 100,000 positives, here 200,000; (b) "our Wikipedia reference set" here means lesson 2's evaluation text (Wikipedia bits per byte), while this very section has just defined "reference set" as a classifier's positives. The same word now names two different things, and the reader has to guess which one.
2. UNEXPLAINED: "reference set" used in lesson 2's sense (evaluation text) right after being redefined; "GPT-3's mix", "OpenWebText2" (glossed, fine); "Two random 10% picks would share about 5%" (how computed: 1% of the pool in both over 19% in either; not shown); "7B-weight models on 138 billion tokens" against Core 41.0 (scale of Core again); the chart's ".io (mostly software)" fine.
3. EXPLAIN BACK: The reference set is the classifier's whole definition of good: change it and the same recipe keeps different pages. In DCLM's 7B test, OH-2.5 + ELI5 gave Core 41.0, Wikipedia 35.7, a 6.3-point spread between best and worst. On our pages a Wikipedia classifier (same negatives) correlates with ours at 0.57 and shares 25% of the union of the two top-10%s (random would be about 5%); against DCLM's it shares 12%. The Wikipedia classifier keeps many more .gov and .edu pages, DCLM's more .io; a Q&A page from a consulting firm is DCLM's 641st and nearly zero for Wikipedia. I could write all of this; why chat answers beat Wikipedia is not given, only that training measures it.
4. QUESTIONS:
   - "It is good text, and in DCLM's test it was one of the worst reference sets at 7B.": why? Is it the encyclopedia style, the narrow topics, or that a Wikipedia-like web page is rare, so the top 10% is filled with odd pages?
   - "What makes a reference set good is what its look-alikes teach a model": is the reference set the same thing as the C4 / Wikipedia "reference set" sparrow is scored on in lesson 2? If you pick by Wikipedia, do you just win on the Wikipedia measure?
   - "Olmo 3 ... widened the reference set": does mixing several positive sets average their tastes, or does one dominate?
5. MISCONCEPTION: that the classifier's reference set and the evaluation reference sets of lesson 2 are the same kind of object, or that picking by Wikipedia must improve the Wikipedia bits per byte.
6. FOLLOW: 3

## 5 Keep rate: where do we cut?

1. LOST AT (main line): "The old version of this page measured the same cut on one WARC file of the same crawl, with the text extracted from HTML: it kept 22% of those pages, and 25% of 50,000 FineWeb rows (October 2026, Advanced)." A newcomer does not know there was an old version of this page, and the number raises a puzzle the page does not resolve: DCLM's cut kept 10% of DCLM's own (extracted) pool, yet 22% of extracted pages from this crawl; so why would cleaner text from the same kind of source keep twice DCLM's own rate? The given reason (WET clutter pushes toward cc) explains 9% versus 22%, not 10% versus 22%.
2. UNEXPLAINED: "the old version of this page"; "10% of a 15-trillion-token crawl" (which crawl or pool is 15 trillion tokens?); "Olmo 3 ... cuts each of 24 topics into 20 quality buckets" ("topics": how are pages put in topics?); "Nemotron-CC ... weights five quality levels" ("weights" as mixing weights is unknown to this reader); the chart's log scale (explained in the caption, fine).
3. EXPLAIN BACK: The keep rate is the share of the pool a filter keeps; the cut is the score of the last page kept, read off the pool's own scores. A fixed 0.5 would keep only 1% here, because 0.5 means "as likely reference as pool" under the 50/50 training mix, not "good"; only the order is used. DCLM's published cut 0.018112 keeps 9.0% of our WET pages (cleaner text scores higher), so our cut is read off our own pool: 0.0146 for the top 10%. Kept pages are long (median 1,500 tokens against 839), so the top 10% of pages is 18.2% of the tokens and the top 30% is 50.4%. DCLM found stricter better at 7B (10%: 41.0, 15%: 39.8, 20%: 38.7), but at larger scale a strict cut forces repeats. Calculation and how it changes: both writable.
4. QUESTIONS:
   - "the median page of our top 10% has 1,500 sparrow tokens, against 839 for all pages": section 2 said length does not count by itself; what makes long pages score high?
   - "DCLM's strict 10% won at 138 billion tokens; longer runs need more.": at what point does repeating a strict pick lose to keeping more? Is there a rule?
   - "it kept 22% of those pages": see LOST AT.
5. MISCONCEPTION: that the keep rate is a share of tokens (it is a share of pages, and the token share is nearly twice as large).
6. FOLLOW: 4

## 6 Classifier bias: what does a high score really reward?

1. LOST AT (main line): "Spelling is a small part of the cause: on the old page's 50,000 FineWeb pages, swapping 88 British spellings for American ones raised the scores of 70% of 2,102 British-domain pages (Advanced)." "70% raised" sounds large, not small; the size of the raise (in score or in keep rate) is what would show it is small, and it is not given. "the old page" again.
2. UNEXPLAINED: "words each classifier saw at least 200 times in training" (why 200; fine as a filter); "long dash U+2014" (fine); how the domain keep rate of .uk relates to the ~10% average (given: "about half the rate", fine); ROC-AUC (defined in the aside, fine); "AskLLM" (defined in the aside); "R² below 0.3" (known); "FineWeb-Edu's (taught by a language model's grades, lesson 8)" (forward reference, fine); "WebOrganizer" (what it measures: domain/topic labels, not explained).
3. EXPLAIN BACK: Classifier bias is whatever a classifier rewards or punishes beyond the content meant, from every difference between its piles; a linear classifier can be read word by word. DCLM's rewards the shape of a chat answer (code-block marks, "Why", "Answer:", "Additionally,") and punishes page furniture, typographic punctuation and the years 2012 to 2017. Ours, trained against WET pages, punishes WET clutter ("©", "2024", "Skip", "Home") and rewards </s>, which counts most on short pages because its push is divided by N; it even splits "it's" by apostrophe. The Wikipedia one rewards encyclopedia words and punishes "you", "we". On our pages DCLM's keeps .uk, .au, .nz at about half the .com rate; people's agreement with a filter (ROC-AUC) does not predict which filter trains best.
4. QUESTIONS:
   - "It punishes ... the years 2012 to 2017 (its negatives were older pages, its positives written in 2023)": on a 2024 crawl, does this push toward recent pages, and is recency itself a bias that hurts?
   - "DCLM's top 10% keeps 10.0% of .com pages but 5.8% of .uk ... about half the rate.": if spelling is a small part, what is the rest?
   - "AskLLM ... matched them best (about 82%) and trained one of the weakest models": why would a filter people agree with train worse? Is it too strict, or does it pick a narrow kind of page?
5. MISCONCEPTION: that bias means the classifier was built badly and could be removed; the page says every difference between the piles is learned, so bias is inherent and only the choice of piles moves it.
6. FOLLOW: 4

## 7 Random control: did the quality stage help sparrow?

1. LOST AT (main line): "All four accuracies sit close to chance at sparrow's size". SciQ is 0.572 and 0.591 against chance 0.25, and ARC-Easy 0.309 against 0.25; the reader checks the table and cannot reconcile "close to chance" with SciQ.
2. UNEXPLAINED: "seed 0" for the random draw (fine); "the probability sparrow gives the right answer ... (Advanced, A3)" (lesson 2 term, fine); the pooled-spread formula is given; "1.4B weights", "22 tasks" (fine).
3. EXPLAIN BACK: A random control is a recipe with the same tokens drawn at random from the same pages the filter chose from; a filter helps only if its pick beats its control at the same compute. Compared with all pages, the top 10% (53.6M tokens) is read 2.985 times against 0.54, so it differs in pages and repeats; the control (38,260 random pages, same tokens) differs only in pages. Two seeds each; gap counted in pooled spreads (square root of the mean of the two squared seed spreads), under 3 is "cannot tell". Result: C4 1.530 against 1.439, 8.9 spreads worse, seeds do not overlap; worse on both contrast sets; better on ARC-Easy, slightly worse on HellaSwag, PIQA and SciQ cannot tell. The control equals all pages read once (1.439 against 1.438), so repeats did not cause the loss.
4. QUESTIONS:
   - "Reading 53.6M tokens three times cost sparrow nothing we can see, so the repeats are not what made the quality pick lose": lesson 3 said about two thirds of trafilatura's C4 gain over WET came from repeating less (5.1 against 2.9 epochs). Is that a contradiction, or does repetition start to hurt only past about three epochs?
   - "It is also worse on both contrast sets ... FineWeb-Edu, ... built to reward exactly the educational pages a quality filter hopes to find": did the pick at least move the page mix toward educational content, and if so why does it not show?
   - "better on ARC-Easy": by 6.4 spreads; is this the one thing the quality pick buys, and does it fit the "answer-shaped" story?
5. MISCONCEPTION: that the C4 loss proves DCLM's filter is bad; the At scale box gives the scale difference, but a newcomer may still generalise.
6. FOLLOW: 4

## 8 Why did the quality pick lose?

1. LOST AT (main line): "The text the classifier reads ...: the first pipeline on extracted text against its own random control, trained by the world when lesson 3's extraction ends." "Trained by the world" (the world as an actor) and "when lesson 3's extraction ends" (lesson 3 already ran extraction, on 20 files; what is still running?) are both unclear. Second stop, same main line: "The evaluation text ...: one more reference set on every new run, 3.5 MB of OH-2.5 and ELI5 texts" uses "reference set" in lesson 2's sense, made of the same sources as section 4's classifier reference set.
2. UNEXPLAINED: "planned before the runs, src/lesson_plan.md" (fine); "rankings of filters agreed with its 7B rankings at a correlation of 0.838" (which correlation, over how many filters); "test 4, pending"; "the world's overnight pair" (summary); why the 10% control and DCLM's 10% have no held-out OH-2.5 + ELI5 number ("kept no model" is said, fine, but it leaves the evaluation-text test without a 10% control).
3. EXPLAIN BACK: Four explanations, each tested by training sparrow on one changed recipe at 160M tokens: (1) the reference set: our OH-2.5 + ELI5 and Wikipedia picks also lost to random on C4 (3.2 and 9.0 spreads), so it is not the reference set; (2) the evaluation text: on held-out OH-2.5 + ELI5 text the two picks could not be told apart and DCLM's 30% equalled its control (1.535), so it is not that the measure is the wrong text; (3) the keep rate: DCLM's top 30% lost by 0.022 on C4 against 0.092 for 10% (one seed, a direction only); (4) WET clutter in the score: pending, on extracted text. Repeats were ruled out in section 7; sparrow's small size cannot be tested. Conclusion: on WET at sparrow's size, every classifier pick lost on C4, and a looser cut lost less. I could write all of it, but not what test 4 will train exactly or when.
4. QUESTIONS:
   - "Not the evaluation text. On held-out OH-2.5 + ELI5 text, the OH-2.5 + ELI5 pick and the Wikipedia pick cannot be told apart": the claim being tested was "the pick helps on answer-shaped text"; that needs the pick against its random control on that text, which exists only for 30%, one seed. Is the test strong enough to rule the explanation out?
   - "and the stricter the cut, the bigger the loss": the 30% result is called "a direction, not a verdict" two paragraphs earlier; is the conclusion stated more firmly than the data allows?
   - "Every quality pick we made from WET pages lost.": DCLM's pick won on ARC-Easy (6.4 spreads); is "lost" about C4 only?
5. MISCONCEPTION: that the question is settled (WET clutter is the cause); the page says test 4 is pending, but a reader may take the "What is left" sentence as the answer.
6. FOLLOW: 3

## Summary for later

1. LOST AT: In the table, the column "Shares of DCLM's top 10%" gives 33% and 12%; those are the section 3 and 4 overlaps measured over the union of two top-10%s (10,432 of 31,248), not shares of DCLM's top 10% (10,432 of 20,840 would be 50%). The label says one thing, the number is the other.
2. UNEXPLAINED: ".uk" keep rates for our two classifiers (6.4%, 7.5%) and ".gov" for ours (10.7%) appear only here; "the world's overnight pair".
3. EXPLAIN BACK: The six ideas are restated consistently with the sections; the summary's fastText formula and keep-rate numbers match.
4. QUESTIONS:
   - "from what size it starts to help on WET text": is the course going to test larger sparrows, or is this left open for good?
5. MISCONCEPTION: reading "Shares of DCLM's top 10%" as "33% of DCLM's picks are also ours".
6. FOLLOW: 4

## End

The three places most likely to make a newcomer give up:

1. Section 2, the push arithmetic: two unexplained output rows, pushes in the hundreds that average to 0.56, and no statement that there is no bias or that the rows are learned. The definition promised "one linear layer"; the walk-through silently becomes a two-row softmax.
2. "Reference set" means two things. Lesson 2 made it the held-out evaluation text (the C4 and Wikipedia reference sets); this lesson redefines it as the classifier's positives (section 4), then uses the old sense in the same section ("our Wikipedia reference set") and in section 8 ("one more reference set ... of OH-2.5 and ELI5 texts", the same sources as the classifier's positives). Together with the 100,000 against 200,000 positives inconsistency (section 3's list, its So far box, section 4's Wikipedia classifier), the reader stops trusting what was trained on what.
3. Section 8's ending: the headline question ("why did it lose?") ends with the main remaining test pending, a one-seed direction promoted to "the stricter the cut, the bigger the loss", and an evaluation-text test with no 10% control. Combined with section 7's "close to chance" (false for SciQ) and the unreconciled tension with lesson 3's repetition finding, the lesson's payoff feels unsettled.

The single change that would help most: give the classifier's positives their own name (for example "the positive set" or "the examples", keeping "reference set" only for lesson 2's evaluation text, or the reverse, but one meaning per word), and in the same pass fix the positive counts so sections 3, 4 and the So far box say the same number.

Smaller fixes worth making: say once in section 2 that fastText's two-label softmax equals σ(w_hq·h − w_cc·h), that it has no bias and that rows are learned; drop or explain "the old page"; correct "All four accuracies sit close to chance"; relabel the summary column as "Overlap with DCLM's top 10% (of pages either keeps)"; soften "the stricter the cut, the bigger the loss" to a direction; reconcile section 2's "length does not count by itself" with the long kept pages of section 5; say how the two folds' scores are merged into one ranking.
