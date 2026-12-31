# Cold read, lesson 7 (text_v3), as a newcomer

## Opening: "Two pages that pass every rule: which one is worth training on?"

1. LOST AT: None (main line). Small hitch: "On Common Crawl's own plain-text version of each page ... which needs no extraction, the other stages leave 208,398 pages": "the other stages" works only if the reader remembers that the WET pipeline skips stage 2; the sentence is long and packs three names (first pipeline without quality, on WET text, WET pipeline) into one clause.
2. UNEXPLAINED: "quality classifier" (named here, defined in section 1, fine); "held-out text" (known from lesson 2); in the figure, "The first pipeline's classifier: 0.636, rank 1,515" (score not yet explained; the caption defers to section 1, fine).
3. EXPLAIN BACK: After the first six stages, the WET pipeline holds 208,398 pages and 294.0M sparrow tokens. Rule filters test the form of a text, not whether it is worth learning from, so a definition page and an empty cashback page both pass. The seventh stage scores every page with a quality classifier and keeps the top 10%. On WET text, sparrow trained on that top 10% did worse on held-out text than sparrow trained on the same number of random tokens from the same pages; the lesson will build a classifier, open it and test why it lost.
4. QUESTIONS:
   - "sparrow trained on the classifier's top 10% scored worse on held-out text than sparrow trained on the same number of tokens picked at random": is quality filtering simply a bad idea, or is something about this setup wrong?
   - "Nobody can read 208,398 pages, so the first pipeline's seventh and last stage asks a model": a model trained on what, labelled by whom?
   - "keeps the 10% of pages with the highest scores": why 10%?
5. MISCONCEPTION: that the lesson will show quality classifiers do not work in general (rather than: on WET text, at sparrow's size, against a random control).
6. FOLLOW: 5

## 1. Quality classifier: how can a model score "good text"?

1. LOST AT: None in the main line. In the "At scale" box (not closed): "the best of the filters it compared in Table 4 (PageRank, semantic deduplication, an embedding classifier, AskLLM, perplexity and others)": AskLLM, embedding classifier and perplexity filter are names only (AskLLM is explained later, in section 6's aside; perplexity is lesson 8).
2. UNEXPLAINED: "the smallest value the classifier prints" (why does it print a floor of 0.00001 when its exact score is 0.0000003?); "AskLLM", "an embedding classifier", "perplexity", "PageRank" (box); "Core score" is explained in the box, fine; "logit(x)" is deferred to section 2 explicitly, fine. Figure: "median 0.00015" and "top 10% starts at 0.0146" (fine, numbers given).
3. EXPLAIN BACK: A quality classifier is trained on two piles: positives (examples of text you want, labelled hq) and random pages of the pool you filter (negatives, labelled cc); nobody labels pages by hand, the pile is the label. Its score for a page is its estimated P(hq | x) = σ(logit(x)), where the logit comes from the page's words. The pipeline sorts the pool by score and keeps the top 10%. DCLM's classifier uses about 200,000 OH-2.5 and ELI5 texts as positives and about 200,000 random DCLM pool pages as negatives; it scores the definition page 0.636 (rank 1,515) and the cashback page 0.00001. It finds text like its positives, using any difference between the piles, not "good writing". I could not write how logit(x) is computed (deferred, as announced).
4. QUESTIONS:
   - "Its score for any page is its estimated probability that the page belongs with the positives": trained on a 50/50 mix, why is the median page at 0.00015? Is this probability meaningful? (Answered in section 5.)
   - "Its positives are about 200,000 texts of two kinds: questions with answers written to train chat assistants ... and answers from Reddit's 'Explain Like I'm Five' forum": why these two? Why not Wikipedia or textbooks? (Answered in section 4.)
   - "this filter gave a Core score ... of 30.2, against 27.5": is 2.7 Core points a lot? No spread is given.
5. MISCONCEPTION: that the score is a calibrated probability that a page is good (0.636 = "64% likely good").
6. FOLLOW: 5

## 2. fastText: how does a linear model read a page?

1. LOST AT: main line, step "Each word's push": "With two labels, the softmax equals the sigmoid of the difference of the two outputs. fastText adds no bias term. So a word's row of 100 numbers times (hq row minus cc row) gives one number". The algebra is right, but the reader must assemble three facts (average, then linear layer, then two-way softmax) to see why the logit is the mean of per-row dot products; the formula comes only after the steps. Also the figure's colour rule ("its own push plus half of each word pair's it is in") appears before push is defined.
2. UNEXPLAINED: "the softmax" over what outputs (the reader assumes a 2 x 100 output matrix; "the two output rows" are not said to be 100 numbers); "</s>" (named "end mark" but why fastText adds one is not said); "bucket" as used for pairs (defined by the hash parenthesis, fine); in the figure, "half of each word pair's it is in" (why half?); "dashed: not in the vocabulary" fine.
3. EXPLAIN BACK: (1) Join the page's lines with spaces and cut at spaces, punctuation and case kept; add the end mark </s> (159 words here). (2) Keep the words in the 3,777,339-word vocabulary (155); OOV words are dropped. (3) Hash each pair of neighbouring words to one of 2,000,000 buckets (158 pairs). (4) Each kept word and pair has a learned row of 100 numbers; average all N = 313 rows. (5) Multiply by (w_hq − w_cc); equivalently each row's push = row · (w_hq − w_cc) and logit = sum of pushes / N = 175.14 / 313 = 0.560. (6) P(hq) = σ(logit) = 0.636; keep if above the pool's top-10% cut 0.0146. Nothing is stored per page beyond the score; the rows and output rows are fixed after training. Because it is a mean, length earns nothing by itself; the end mark weighs more on short pages. I could not write how the rows are learned (training is only named in section 3).
4. QUESTIONS:
   - "Each of the 158 neighbouring pairs ... is hashed into a bucket": do pairs involving the 4 OOV words still count? (Apparently yes, since N = 155 + 158, but the page does not say so outright.)
   - "the dash in the title, '–', at −479.8": does this mean one typographic dash can sink a short page? How much does one feature move the final score after dividing by N?
   - "Because the score is a mean, a long page gets no credit for length itself": then why, in section 5, are kept pages long?
5. MISCONCEPTION: that a push is the feature's direct contribution to the logit (it is divided by N), so "–" at −479.8 would look catastrophic; or that removing a negative word raises the score by its push.
6. FOLLOW: 4

## 3. Training one on our pages

1. LOST AT: main line: "of the pages either one puts in its top 10%, 33% are in both (10,432 of 31,248)". No baseline is given here for what chance overlap would be, so a reader cannot tell if 33% is high or low (the 5% baseline arrives only in section 4).
2. UNEXPLAINED: "minCount=1" (in the code); "2,959,602 words" (the vocabulary size, by analogy with section 2, but not said); how fastText trains (SGD on softmax loss, implied by "learning rate 0.05, 5 passes"); whether both classifiers share the same 100,000 positives ("drawn at random" once; section 4 says "100,000 per classifier"); "system turns" (an example is given, fine).
3. EXPLAIN BACK: (1) Draw 100,000 positives, half OH-2.5 conversations, half ELI5 question-and-answer pairs, labelled hq. (2) Split the 208,398 WET pages at random into two halves; take 100,000 pages of one half as negatives, labelled cc. (3) Write one line per example (label, space, text joined with spaces), shuffle, train with DCLM's settings (dim 100, lr 0.05, 5 epochs, word pairs, 2,000,000 buckets): 43 s. (4) Score every page of the other half (26 s). (5) Swap halves and repeat. (6) Rank all pages together by the score of the classifier that did not see them; the scales agree well enough (each half has 10.0% in the joint top 10%). Ours agrees with DCLM's only in part (Spearman 0.78, 33% overlap), because both piles differ. I could not write the training update itself.
4. QUESTIONS:
   - "Positives: 100,000 texts labelled hq ... drawn at random": do the two fold classifiers use the same positives or different draws?
   - "33% are in both": is that close agreement or poor? Compared to what?
   - "lack the system turns ... probably behind DCLM's top features": why did we drop the system turns, if DCLM kept them; are we then not testing DCLM's recipe?
5. MISCONCEPTION: that "DCLM's recipe" reproduces DCLM's classifier; or that cross-fitting is needed because of overfitting on positives (it is about negatives).
6. FOLLOW: 4

## 4. Positives: who decides what "good" means?

1. LOST AT: None in the main line. In the predict aside: "The best and the worst positives are 6.3 points apart": no spread for Core is given, so the reader cannot judge the size (it reads as large, but lesson 2 taught to count gaps in spreads).
2. UNEXPLAINED: "Core" spread or noise; "OpenWebText2" (explained in parentheses, fine); "GPT-3's mix" (fine); "UltraChat-200k", "WildChat-1M" (aside, explained as chat sets, fine). Chart: ".io" "(mostly software)" fine.
3. EXPLAIN BACK: The positives are a classifier's whole definition of good. DCLM trained 7B models on 138B tokens with only the positives changed: OH-2.5 + ELI5 gave Core 41.0, Wikipedia 35.7. On our pages, a classifier trained the same way but with Wikipedia positives correlates with ours at only 0.57 and shares 25% of top-10% picks (chance would be about 5%: 1% in both of 19% in either); against DCLM's it shares 12%. It keeps far more .gov and .edu pages (28%, 20% against 4.5%) and fewer .io. Which positives are good can only be measured by training.
4. QUESTIONS:
   - "Instruction data plus Reddit answers, by a wide margin": why would chat answers be better positives than Wikipedia? No reason is offered beyond "only training measures".
   - "The two classifiers share their negatives; only the positives differ": the Wikipedia classifier is then compared with DCLM's (12%), which differs in negatives too; how much of the 12% is the negatives?
   - "a consulting firm's question-and-answer page about medical-office services is DCLM's 641st best": is that a bad keep or a good one?
5. MISCONCEPTION: that the best positives are "the best text" (Wikipedia); or, the opposite, that OH-2.5 + ELI5 is shown to be best for sparrow too.
6. FOLLOW: 5

## 5. Keep rate: where do we cut?

1. LOST AT: main line: "But 10% of a 15-trillion-token crawl is 1.5 trillion tokens, and a model that needs more must repeat them." Which crawl is 15 trillion tokens (DCLM's pool? one Common Crawl crawl? all of them)? The number appears from nowhere.
2. UNEXPLAINED: "15-trillion-token crawl"; "filtered FineWeb's way" and "50,000 FineWeb rows" (FineWeb rows known from lesson 1, fine); "topic" in the Olmo 3 aside ("drops the bottom of each topic"); "Nemotron-CC" (sources only).
3. EXPLAIN BACK: The keep rate is the share of the pool kept; the cut is the score of the last page kept, read off the pool's own scores (here 0.0146 for 10%). A fixed score such as 0.5 does not work: trained on a 50/50 mix, 0.5 says nothing about a real pool, only 1% of our pages reach it, and only the order is used. DCLM's published cut 0.018112 keeps 9.0% of our WET pages, 22% of one extracted WARC file and 25% of FineWeb rows, partly because WET menu and footer words push toward cc. Kept pages are long (median 1,500 tokens against 839), so 10% of pages is 18.2% of tokens. DCLM's 7B tests found stricter better (41.0, 39.8, 38.7 for 10, 15, 20%), but strict cuts force repetition at scale.
4. QUESTIONS:
   - "The pages a classifier likes are long": section 2 said the score is a mean and gives no credit for length, and section 6 says ours favours short pages through the end mark; why are DCLM's kept pages long?
   - "stricter was better": up to where? Would 5% be better still?
   - "So the cut must be read off the pool being filtered": if each pool sits at a different share above a fixed cut, does keeping 10% of a better pool throw away good pages?
5. MISCONCEPTION: that a page with score 0.018 is "probably bad" and the filter therefore keeps junk; or that 10% of pages means 10% of tokens.
6. FOLLOW: 4

## 6. Classifier bias: what does a high score really reward?

1. LOST AT: main line: "That is a disparity; its causes are mixed." The paragraph then gives spelling (a small part), the two other classifiers' .uk and .gov rates, and the medical page, but never names what the other causes are, so the reader cannot assemble the argument. The .gov numbers in a paragraph about British domains are a non sequitur.
2. UNEXPLAINED: "U+2014" (a Unicode code point; fine for an engineer); "the keep set" in the spelling test (of the 2,102 FineWeb pages' own top 10%? of DCLM's cut?); "logit by 0.065" (meaningful scale?); "ROC-AUC" (explained in aside, fine); "R² below 0.3 for the two tasks DCLM reports it on" (which tasks?); "FineWeb-Edu's" classifier (deferred to lesson 8, fine).
3. EXPLAIN BACK: A linear classifier can be read: each word's push is in the model file. DCLM's rewards chat-answer shape (code fences, "Why", "Answer:", "Additionally,") and punishes page furniture, typographic punctuation and years, because its negatives contain them and its positives do not. Ours, trained against WET pages, punishes WET clutter ("©", "2024", "Skip", "Home") and rewards the end mark, which acts as a short-page signal since our positives are shorter; it even splits "it's" by apostrophe. The Wikipedia one rewards encyclopedia style and punishes "you", "we". DCLM's top 10% keeps .uk, .au, .nz pages at about half the .com rate; spelling explains a small part. People's agreement with a filter (AskLLM best) does not predict which filter trains the best model.
4. QUESTIONS:
   - "its causes are mixed": what are the causes, other than spelling?
   - "the positives rarely contain years, so it punishes whatever years its negatives contain": does the classifier then systematically drop recent pages, and does that matter for a model's knowledge?
   - "What looks good to a reader is not what trains a model best": then what does make a page train a model well?
5. MISCONCEPTION: that the classifier has a deliberate bias against British pages (rather than a side effect of every difference between piles); or that the push chart ranks the words that most change real scores (they are pre-averaging pushes).
6. FOLLOW: 4

## 7. Random control: did the quality stage help sparrow?

1. LOST AT: main line: "a narrow pick suffering more from repeats is not ruled out (section 8)". "Narrow" is not defined (less varied pages? fewer topics?), and why a narrow pick would suffer more from repeats is not said.
2. UNEXPLAINED: "narrow pick"; why PIQA's and SciQ's spreads (0.0060, 0.0164) are above their floors and others sit at the floor (implied by the rule, fine); "the probability of the right answer" (lesson 2 secondary, fine).
3. EXPLAIN BACK: A random control is a recipe of the same tokens drawn at random from the same pages; a filter helps only if it beats its control at the same compute. Calculation: the top 10% holds 53.6M tokens, read 2.985 times in 160M; the control (38,260 random pages, 53.6M tokens) repeats as often, so only the choice of pages differs. Each recipe gets two seeds; gap in spreads = mean difference / pooled spread, pooled = sqrt of the mean of the two squared seed spreads, never below the noise floor (C4 0.0114); under 3 is cannot tell. Result: the quality pick is worse on C4 by 0.092 bits per byte, 8.0 spreads, seeds not overlapping; worse on Wikipedia and FineWeb-Edu; better on ARC-Easy (3.6); others cannot tell. The control equals all pages (0.0 spreads), so repetition alone does not explain it.
4. QUESTIONS:
   - "HellaSwag, ARC-Easy and PIQA sit close to chance at sparrow's size": then how much weight does the ARC-Easy "better" carry?
   - "It is also worse on both contrast sets, even educational FineWeb-Edu": why would answer-like pages be worse on educational text?
   - "Those runs were 23 times larger than sparrow in weights and 180 times longer": is it expected that filtering helps only at larger size, and why?
5. MISCONCEPTION: that the pick lost because it was repeated 3 times (the control repeats as often); or that DCLM's result is contradicted (different size, different measure, different text).
6. FOLLOW: 5

## 8. Why did the quality pick lose?

1. LOST AT: main line: "Six explanations fit; each run below changes one thing at the same 160M tokens". The six explanations are not listed before the table, so the reader meets rows without knowing which hypothesis each tests; then "so explanations 3 and 4 change together" refers to numbers that only appear in the closing verdict list. Second stop: "(4,538 held-out OH-2.5 and ELI5 texts; the same count as section 4's overlap by chance)": reads as "the count section 4's overlap would have by chance", which is wrong; it means a coincidence.
2. UNEXPLAINED: the numbering of explanations 1 to 6 before the verdict list; "the same count as section 4's overlap by chance"; "1.0 pooled spreads; this set has no floor" (why no floor: no FineWeb three-seed run on it, inferred only); "2.0 floor spreads" (spreads at the floor, inferable); "narrow pick" (again, under Repetition); "src/lesson_plan.md" (provenance, fine); the pending last row "trained by the world after the extraction ends" (what will it compare?).
3. EXPLAIN BACK: Six explanations: (1) the positives, (2) the evaluation text, (3) the cut, (4) repetition, (5) WET text instead of extracted text, (6) sparrow's size. Each "top pages" row is taken to 53.6M tokens and compared with the 10% control. Changing the positives does not fix it: our OH-2.5 + ELI5 pick loses by 3.2, our Wikipedia pick by 6.1. On text like DCLM's positives the picks cannot be told apart, and at 30% DCLM's pick and its control tie (weak test). DCLM's top 30% loses only 0.022 (one seed, direction only), but it also repeats only 1.08 times, so cut and repetition are tangled. Extracted text is pending; model size cannot be tested. I could not write what the lesson concludes a practitioner should do.
4. QUESTIONS:
   - "1, positives: ruled out as the fix here": our OH-2.5 + ELI5 pick lost by only 3.2 against DCLM's 8.0; is that not partly a fix, or just noise (its seeds differ by 0.051)?
   - "A looser cut seems to lose less, but the 30% pair is also read 1.08 times": could a run at 30% with repetition matched to 2.985 have separated 3 and 4?
   - "whether the pick helps a model of sparrow's size there cannot be tested here": then is the course's quality stage kept or dropped in the running pipeline?
5. MISCONCEPTION: that the lesson proves quality classifiers hurt; or that "ruled out" for positives means positives do not matter (section 4 showed they change the picks a lot).
6. FOLLOW: 3

## Summary for later

1. LOST AT: None.
2. UNEXPLAINED: "folds" (defined only in a closed aside of section 3); "noise floor and epoch (re-defined)" fine.
3. EXPLAIN BACK: Restates the six ideas with their key numbers; the table compares the three classifiers by what they reward, overlap with DCLM's and .gov/.uk keep rates. Open: whether the stage helps on extracted text and from what model size; lesson 8 tries LLM grading, perplexity and target-set selection.
4. QUESTIONS:
   - "folds" appears as a new term although the main line never used it: where was it taught?
   - "from what model size it starts to help on WET text": will the course test this?
5. MISCONCEPTION: that the table's "Rewards" column is a measured ranking rather than a reading of top pushes.
6. FOLLOW: 5

## End

Three places most likely to make a newcomer give up:
1. Section 8's opening and table: six explanations announced but not listed, rows to map onto them by guesswork, "explanations 3 and 4" referred to before they are numbered, and the confusing "the same count as section 4's overlap by chance".
2. Section 2's "Each word's push" step: softmax to sigmoid to row times (hq row minus cc row), with the figure's colour rule ("half of each word pair's") met before push is defined; the reader must reassemble the formula from three sentences before the formula itself appears.
3. Section 6's ".uk" paragraph: "its causes are mixed" with no named causes and .gov rates mixed in, plus the unresolved tension with section 5 (the score is a mean and the end mark favours short pages, yet kept pages are long).

Single change that would help most: open section 8 with the six explanations as a short numbered list, each one line saying what it claims and which table row (or none) tests it, so every row, paragraph and the closing verdict list refer back to the same numbers.
