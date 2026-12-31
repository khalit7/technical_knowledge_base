# Cold read, lesson 7 (text_v2): "Quality classifiers: fastText on a reference set"

Reader: an ML engineer who knows only lessons 0 to 6's summaries.

---

## Opening ("Two pages that pass every rule: which one is worth training on?")

1. LOST AT: None. "Where we are" recaps the pool, sparrow, seed spreads and the WET pipeline (208,398 pages, 294.0M tokens), and the problem is concrete.
2. UNEXPLAINED: "hq" (used in the figure caption as "P(hq)" only later; here the score is unnamed, so this is fine). "rank 1,515 of 208,398" is clear. Nothing material.
3. EXPLAIN BACK: After lessons 3 to 6, the WET pipeline keeps 208,398 pages. Rules test the form of a text, not whether it is worth learning from, so a definition page and an empty cashback page both pass. The seventh stage is a quality classifier: it scores every page and keeps the top 10%. On WET text, sparrow trained on that top 10% was worse on held-out text than sparrow trained on the same number of random tokens from the same pages, and this lesson asks why.
4. QUESTIONS:
   - "sparrow trained on the classifier's top 10% scored worse on held-out text than sparrow trained on the same number of tokens picked at random": worse on which held-out text? Is that C4, which lesson 2 said rewards text like itself?
   - "the pipeline keeps the 10% of pages with the highest scores": why 10%, and is it 10% of pages or of tokens?
5. MISCONCEPTION: that the lesson will show quality classifiers do not work in general (rather than on WET text at sparrow's size).
6. FOLLOW: 5

## 1. Quality classifier: how can a model score "good text"?

1. LOST AT: None in the main line. In the "At scale" box: "(PageRank, semantic deduplication, an embedding classifier, AskLLM, perplexity and others ...)": a list of filters, none explained here (semantic deduplication was only named in lesson 6). Harmless, as a list.
2. UNEXPLAINED: what "hq" and "cc" stand for (presumably "high quality" and "Common Crawl"; the page says only "the positives' side" and "the crawl side"); "OpenHermes 2.5 collection" beyond "questions with answers written to train chat assistants"; "the smallest value the classifier prints" (why fastText prints a floor of 0.00001); "PageRank", "an embedding classifier", "AskLLM", "perplexity" (box); "Table 4". Figure: "median 0.00015" and "top 10% starts at 0.0146" are stated, fine.
3. EXPLAIN BACK: A quality classifier is trained to separate example texts you want (positives, label hq) from random pages of the pool (negatives, label cc); no person labels a page, the pile it came from is its label. Its score is P(hq | x) = σ(logit(x)), and the pipeline keeps pages whose score is in the top 10% of the pool's scores. The first pipeline uses DCLM's classifier: about 200,000 OH-2.5 and ELI5 texts against about 200,000 random rule-filtered extracted pages from DCLM's pool. It gives the definition page 0.636 (rank 1,515, kept) and the cashback page 0.0000003 (removed). It finds text like its positives, including unintended differences such as year, typography and length. I could write all of this; how logit(x) is computed is deferred to section 2, as the page says.
4. QUESTIONS:
   - "Its positives are about 200,000 texts of two kinds: questions with answers written to train chat assistants ... and answers from Reddit's 'Explain Like I'm Five' forum": why would chat-assistant data be the target for pretraining text? The page gives no reason DCLM chose these (section 4 gives only the result).
   - "Some negatives are good pages, so the labels are noisy by design" (aside): does the noise matter for a ranking, or only for the probability values?
   - "the top 10% starts at 0.0146": if a kept page scores only 0.0146, is it really "like the positives"? (Answered in section 5.)
5. MISCONCEPTION: that P(hq) is a calibrated chance the page is good, so 0.636 means "probably good" (section 5 corrects this).
6. FOLLOW: 5

## 2. fastText: how does a linear model read a page?

1. LOST AT: None that stops the reader, but the step "With two labels, fastText's softmax is the sigmoid of the difference of the two outputs, and there is no bias term, so a word's row of 100 numbers times (hq row minus cc row) gives one number" (main line) packs three facts into one sentence; an ML engineer can derive it, but has to pause. Small arithmetic snag: "(−916.9 + 1,092.1) / 313 = 175.1 / 313": −916.9 + 1,092.1 = 175.2, not 175.1 (rounding of the parts, not said).
2. UNEXPLAINED: why fastText appends an end mark "</s>" and whether it is counted among the 155 vocabulary words (it seems so: 158 words + </s> = 159, 155 found, 4 missing words named); how the rows and output rows are trained (which loss: "loss="softmax"" appears only in section 3's code); "the old page, a laptop, October 2026" (aside: what "the old page" is); "Advanced, A1"; the colour rule "its own push plus half of each word pair's it is in" (why half: each pair has two words; inferable).
3. EXPLAIN BACK: fastText is a linear text classifier. Steps for one page: (1) join its lines with spaces and cut at spaces into words, case and punctuation kept, plus an end mark </s>; (2) look each word up in the vocabulary (3,777,339 words for DCLM's); words not found are dropped; (3) hash each pair of neighbouring words into one of 2,000,000 buckets; (4) each found word and each pair owns a learned row of 100 numbers; average all N rows (here 155 + 158 = 313); (5) multiply the average by (w_hq − w_cc), giving the logit; (6) P(hq) = σ(logit). Because everything is linear, each feature's push = row_f · (w_hq − w_cc) is one number, and logit = (1/N) Σ push_f; for the definition page, word pushes sum to −916.9 (the dash "–" alone −479.8), pair pushes to +1,092.1, logit 0.560, P(hq) 0.636. Nothing is stored beyond the model file; per page only the sum of pushes and N are needed. I could write the loop fully; I could not say how the rows were learned.
4. QUESTIONS:
   - "Because the score is a mean, a long page gets no credit for length itself": yet section 5 says the kept pages are long. Why, if length gets no credit?
   - "the dash in the title, '–', at −479.8 (a typographic dash; chat assistants and forum posts type a hyphen)": one character pushes as much as half the page's words together; is the score that fragile, could one dash in a title decide a page's fate?
   - "on our pages 'How is' and 'and retailers' land in the same bucket ... and push by exactly the same amount" (aside): how much do such collisions distort scores in practice?
5. MISCONCEPTION: that adding good words always raises a page's score; because the score is an average, adding neutral text dilutes it (the page implies this but does not say it).
6. FOLLOW: 4

## 3. Training one on our pages

1. LOST AT: None in the main line. In the main line the step "Rank all 208,398 pages by score, each page with the score of the classifier that did not train on it" invites a pause: scores from two different models are merged into one ranking without saying they are comparable (the aside says only that the two "rank pages slightly differently").
2. UNEXPLAINED: "system turns" (explained only later in the same section by the example "You are an AI assistant..."; fine); "minCount=1", "lr", "epoch=5" in fastText's sense (passes, said in the list); "2,959,602 words" (the vocabulary size of our model, by analogy with DCLM's 3,777,339, not said); the leftover 3,941 pages of a half that were not drawn as negatives (implicitly scored by the other classifier, not said); "Spearman" (defined inline, fine).
3. EXPLAIN BACK: We trained our own classifier with DCLM's recipe. Steps: (1) positives: 100,000 texts, half OH-2.5 conversations (user and assistant turns), half ELI5 questions with an answer, labelled hq; (2) split the 208,398 WET pages at random into two halves; take 100,000 pages of one half as negatives, labelled cc; (3) write one line per example (label, space, text with lines joined), shuffle; (4) train with rows of 100 numbers, learning rate 0.05, 5 passes, word pairs, 2,000,000 buckets (43 s on 6 threads); (5) score the other half (26 s); (6) swap halves and repeat; (7) rank all pages, each by the classifier that did not see it. It agrees with DCLM's only in part: rank correlation 0.78, 33% of the union of top-10% sets shared, because both piles differ (WET negatives, half as many positives, no system turns).
4. QUESTIONS:
   - "keep from the top": are two classifiers' scores on the same scale, so that merging them into one ranking is fair?
   - "our positives are half as many, and lack the system turns ... behind DCLM's top features 'an AI', 'You are' and 'assistant.'": so DCLM's classifier rewards pages containing "You are" and "assistant."? Does that mean it partly rewards chat-template text on the web?
   - "33% are in both": is 33% high or low? (Section 4 gives the random baseline, 5%, only later.)
5. MISCONCEPTION: that "DCLM's recipe" fixes the classifier, so ours should reproduce DCLM's picks; the page corrects this, but a newcomer may blame the 0.78 on noise rather than on the piles.
6. FOLLOW: 4

## 4. Positives: who decides what "good" means?

1. LOST AT: None in the main line. "Two random 10% picks would share about 5%" is stated without the calculation (10% × 10% = 1% of pages in both, over a union of 19%, about 5%); a reader can work it out but must stop to.
2. UNEXPLAINED: "Core scores" (defined in section 1's box, so fine if the box was read); "GPT-3's mix", "OpenWebText2" (glossed in the aside); "UltraChat-200k and WildChat-1M" (glossed as chat conversations); "the November 2023 dump" (of Wikipedia, inferable). Odd coincidence: "the Wikipedia one shares 12% (4,538 of 37,142)" and section 8's "4,538 held-out OH-2.5 and ELI5 texts": the same number for two unrelated counts; a careful reader suspects a copy error (one of them may be wrong).
3. EXPLAIN BACK: The positives are the classifier's whole definition of good. DCLM trained 7B models with only the positives changed: OH-2.5 + ELI5 gave Core 41.0, GPT-3's mix 37.5, Wikipedia 35.7, OpenWebText2 34.7. On our pages, a classifier with Wikipedia positives (same negatives) correlates with ours at only 0.57 and shares 25% of the top-10% union (random would be about 5%), and 12% with DCLM's. It keeps .gov at 28% and .edu at 20% where DCLM's keeps 4.5% of each, and .io the other way round. What makes positives good is what their look-alikes teach a model, which only training measures.
4. QUESTIONS:
   - "It is good text, and in DCLM's test it was one of the worst positives at 7B": why? The page gives no reason (a guess such as "Wikipedia look-alikes are narrow" or "answer-shaped text resembles the benchmark questions" is not offered).
   - "OH-2.5 + ELI5 41.0": since Core is 22 tasks, many of them question answering, does answer-shaped positives win because the tests are answer-shaped?
   - "the Wikipedia classifier keeps 28% of the 932 .gov pages": is that good or bad for a model?
5. MISCONCEPTION: that the best positives are simply "higher quality text", so a better-written reference set always gives a better filter.
6. FOLLOW: 4

## 5. Keep rate: where do we cut?

1. LOST AT: Main line: "On one WARC file of the same crawl, extracted from HTML and filtered FineWeb's way (the October 2026 version of this page, Advanced), it kept 22%": "the October 2026 version of this page" is unexplained (the reader does not know the lesson had an earlier version or what it measured). Minor: "its 0.5 means 'as likely reference as pool'" reuses "reference" right after section 1 promised to say "positives".
2. UNEXPLAINED: "the October 2026 version of this page"; "15-trillion-token crawl" (section 1 said DCLM-baseline, the top 10%, is 3.8 trillion tokens, which suggests a pool of tens of trillions; which crawl is 15 trillion tokens?); "topic" in the Olmo 3 box ("drops the bottom of each topic": how topics are assigned); "Advanced, A4"; "Nemotron-CC" in the sources (not in the text).
3. EXPLAIN BACK: The keep rate is the share of the pool a filter keeps; the cut is the score of the last page kept, read off the pool's own scores. A fixed score fails: half our pages score below 0.00015 and only 1% reach 0.5, because 0.5 only means "as likely positive as pool" under the 50/50 training mix. DCLM's published cut 0.018112 kept 10% of DCLM's pool but 9.0% of our WET pages and 22% of one extracted file, because pools differ (WET menu words push toward cc). Pages are not tokens: kept pages are long (median 1,500 tokens against 839), so the top 10% of pages hold 18.2% of tokens. DCLM found stricter better at 7B (10%: 41.0, 15%: 39.8, 20%: 38.7), but a strict cut on a finite crawl forces repetition.
4. QUESTIONS:
   - "the top 10% of pages (20,840) hold 18.2% of the tokens": when DCLM says "top 10%", is it 10% of pages or tokens? Does that change how its 3.8 trillion tokens relate to its pool?
   - "the median page of our top 10% has 1,500 sparrow tokens": why are high-scoring pages long if section 2 said length earns no credit?
   - "stricter was better": better at a fixed token budget with or without repetition? Does that hold when the pick must be repeated, as for sparrow?
5. MISCONCEPTION: that a page above the cut is "probably good" (the check-yourself aside fixes this, but it is closed).
6. FOLLOW: 4

## 6. Classifier bias: what does a high score really reward?

1. LOST AT: None in the main line. One pause: "Its strongest positive feature is the end mark </s> (+964.2): one per page, so it weighs most on short pages, and our positives are shorter than our pool's pages": a feature present once in every example of both piles still learns a large push; the reason (its weight in the average grows as the text shrinks, so it acts as a length signal) is implied, not stated.
2. UNEXPLAINED: "U+2014" (a Unicode code point; fine for an engineer); "the keep set" in the spelling test (which cut, on FineWeb pages: DCLM's 0.018112 or a top 10%?); "(October 2026, Advanced)" again; "ROC-AUC" (defined inline in the aside); "Core about 28.5, against over 31" (at which model size? section 1 said 30.2 at 1B); "Appendix N"; "WebOrganizer" (named, no gloss of how it assigns domains).
3. EXPLAIN BACK: Classifier bias is what a classifier rewards or punishes beyond intended content; it comes from every difference between positives and negatives, and a linear classifier's pushes show it. DCLM's rewards chat-answer shape (code fences, "Why", "Answer:", "Edit:") and punishes page furniture, typographic punctuation and years; ours, trained against WET pages, punishes WET clutter ("©", "2024", "Skip", "Home") and rewards the end mark, a short-text signal, and even splits "it's" by apostrophe type; the Wikipedia one rewards encyclopedia words and punishes "you", "we". DCLM's top 10% keeps .uk, .au and .nz pages at about half the .com rate; British spelling explains a small part (logit +0.065, 13 pages moved). DCLM found people agree with filters poorly as a predictor of which trains best (AskLLM agreed most, trained among the weakest).
4. QUESTIONS:
   - "That is a disparity; its causes are mixed. Spelling is a small part": what are the other causes? The page names none.
   - "years such as 2012 and 2017 ... ours punishes 2023 and 2024": does that mean a quality filter systematically drops recent pages, and so recent knowledge?
   - "What looks good to a reader is not what trains a model best" (aside): then what does it track? Is it the benchmark shape again?
5. MISCONCEPTION: that bias is a flaw of DCLM's particular classifier, fixable by choosing better positives; the page says it comes from any difference between the piles, so every classifier has some.
6. FOLLOW: 4

## 7. Random control: did the quality stage help sparrow?

1. LOST AT: None. The long verdict sentence ("A verdict counts the gap in pooled spreads: ... but never smaller than the course's noise floor, FineWeb's three-seed spread for that measure (C4 0.0114), because two seeds can agree by chance; under 3 is 'cannot tell'.") is dense but every part is from lesson 2 or defined here. I checked the table: every gap divides out correctly (C4 0.091 / 0.0114 = 8.0; ARC-Easy 0.015 / 0.0041 = 3.7; Wikipedia 0.101 / 0.0139 = 7.3).
2. UNEXPLAINED: "Spread used" values that are not the floor (PIQA 0.0060, SciQ 0.0164): computed from the seeds, inferable from the rule but the seed values are not shown; "Advanced, A3"; "Table 1".
3. EXPLAIN BACK: A random control is a recipe of the same tokens drawn at random from the same pages; a filter helps only if its pick beats the control at the same compute. The control is needed because the top 10% (53.6M tokens) is read 2.985 times in 160M tokens while all pages are read 0.54 times, so against all pages two things differ. Verdict: gap divided by the pooled spread (square root of the mean of the two recipes' squared seed spreads), floored at FineWeb's three-seed spread; under 3 is cannot tell. Result on WET text: the pick is worse on C4 by 0.092 bits per byte (8.0 spreads, four seeds not overlapping) and worse on both contrast sets, better on ARC-Easy (3.6), cannot tell on the rest. The control equals all pages (1.439 against 1.438), so repetition alone does not explain the gap.
4. QUESTIONS:
   - "made sparrow worse at predicting ordinary held-out web text": lesson 2 said each reference set rewards text like itself; the pick drops chatty and dated web pages, so is C4 measuring that the pick is unlike C4, rather than worse?
   - "better on ARC-Easy": the pick is answer-shaped and ARC-Easy is a question test; is that gain the same kind of match?
   - "DCLM's own test points the other way": is it sparrow's size, or that DCLM judged on tasks and we on held-out text? (Section 8 takes this up only partly.)
5. MISCONCEPTION: that "worse on C4" means the pick contains worse text; it may be text less like C4 (the FineWeb-Edu contrast argues against this only weakly, 3.4 spreads).
6. FOLLOW: 4

## 8. Why did the quality pick lose?

1. LOST AT: Main line, first stop at the table row "Ours, positives OH-2.5 + ELI5, top pages | 19,677 | ... | +3.2, worse": "top pages" is not defined (why 19,677 and 21,984 pages rather than 20,840? presumably the top pages up to the same 53.6M tokens), and the column "C4 gap to its control" does not say which control these rows use (only by recomputing does it come out as the 10% random control). Second stop: "a narrow pick suffering more from repeats is not ruled out, and test 3 fits it": the explanations are not numbered, so "test 3" has to be guessed (it is "The cut", the third paragraph).
2. UNEXPLAINED: "top pages" (rows 3 and 4); "test 3"; "2.0 floor spreads"; "no floor exists for this set" (why that means pooled spreads from seeds only); "not measured" for both 10% rows on the answer-shaped set (why the key comparison, pick against its control on answer-shaped text, was not run); "src/lesson_plan.md" (a file the reader cannot see); "a narrow pick" (what makes a pick narrow); "DCLM Fig. 3"; "correlation of 0.838" (which correlation).
3. EXPLAIN BACK: Each explanation was tested by one more sparrow run changing one thing. Positives: picks from our OH-2.5 + ELI5 and Wikipedia classifiers also lose to the random control on C4 (3.2 and 6.1 spreads), so positives do not rescue it. Evaluation text: on a held-out set like DCLM's positives, our two picks cannot be told apart and DCLM's top 30% equals its control (1.535), but the test has little power. Cut: DCLM's top 30% loses by only 0.022 against 0.092 at 10% (one seed each), but repetition falls too (1.08 epochs), so cut and repetition are tangled. Repetition: the 10% control equals all pages, so repetition alone does not explain it, though a narrow pick may suffer more from repeats. The text read (WET with menus) is untested until the extracted-text run finishes; sparrow's size cannot be tested. I could not write which control each row is compared with or how the "top pages" rows were cut.
4. QUESTIONS:
   - "and DCLM's top 30% and its random control both score 1.535": why not measure the 10% pick and its 10% control on the answer-shaped set, the direct test of the explanation? The page says only that the earlier runs did not measure it.
   - "a narrow pick suffering more from repeats is not ruled out": could it be tested directly, for example the top 10% read 0.54 times against a 10%-sized control read 0.54 times (a shorter run)? Why was it not?
   - "sparrow's size is the one explanation the course cannot test": then is the lesson's lesson "quality classifiers do not help small models", or "we do not know"? The section ends without a ranking of which explanation is most likely.
5. MISCONCEPTION: that the section found the cause; it found that positives do not rescue the pick and that a looser cut loses less, while the cause stays open. A newcomer may also read the 30% row as a verdict despite "no verdict".
6. FOLLOW: 3

## Summary for later

1. LOST AT: None, but the closing table introduces numbers the body never gave: "Ours, OH-2.5 + ELI5 ... 10.7% / 6.4%" and "Wikipedia ... 28.4% / 7.5%" (.uk rates for our classifiers appear only here). "our two classifiers' picks lost too (6.1 and 3.2)" lists them without saying which is which (Wikipedia 6.1, OH-2.5 + ELI5 3.2).
2. UNEXPLAINED: the .uk rates of our two classifiers; "short texts" as a reward of ours (said in section 6 via the end mark, fine).
3. EXPLAIN BACK: The six ideas restate the sections accurately; the open question is whether the quality stage helps on extracted text and from what model size it helps on WET text.
4. QUESTIONS: "from what model size it starts to help on WET text": will the course ever answer it, given it cannot train larger models?
5. MISCONCEPTION: that the table's overlap column (33%, 12%) is between the two of ours; it is each against DCLM's.
6. FOLLOW: 5

---

## The three places most likely to make a newcomer give up

1. Section 8's table and its paragraphs: rows "top pages" with unexplained page counts and unstated controls, one-seed rows next to two-seed rows, "test 3" pointing at unnumbered paragraphs, and an ending that lists five partial results without saying which explanation is still standing. After seven sections building to "why did it lose?", the reader gets no plain answer.
2. Section 2's push step: softmax with two labels as a sigmoid of a difference, no bias, row times (w_hq − w_cc), then pushes in the hundreds averaged down to 0.56, all in three sentences (plus a total that does not add exactly: 175.2 shown as 175.1).
3. Section 7's verdict rule in one long sentence (pooled spread, square root of mean squares, floor from FineWeb's three seeds, under 3 cannot tell) right before a seven-row table; each part is known, but together they are where a reader skims and stops checking.

## The single change that would help most

In section 8, number the explanations (1 positives, 2 evaluation text, 3 cut, 4 repetition, 5 text read, 6 size), say under the table that the "top pages" rows take each classifier's top pages up to the same 53.6M tokens and are compared with the same 10% random control, and close with one line per explanation: ruled out, weakened, not ruled out, or untested (positives: ruled out as the fix; evaluation text: untested at 10%; cut and repetition: not ruled out, tangled; text read: pending; size: untestable).
