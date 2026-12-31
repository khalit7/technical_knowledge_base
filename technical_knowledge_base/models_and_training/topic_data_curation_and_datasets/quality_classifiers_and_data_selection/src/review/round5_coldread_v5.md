# Cold read, lesson 7 (text_v5): "Quality classifiers"

Reader: an ML engineer (PyTorch, losses, Adam, basic probability, logistic regression), who knows only lessons 0 to 6's summaries about how training data is made.

---

## Opening: "Two pages that pass every rule: which one is worth training on?" (with the two-pages figure)

1. **LOST AT:** None in the main line. A small hitch in the figure: the definition page is labelled "6 lines" but shows about ten lines; a reader works out that long lines are wrapped for display, but the label and the picture disagree at first glance.
2. **UNEXPLAINED:** "0.636" and "0.00001" in the figure (the caption points to section 1, which is fine); "held-out text" (which text? C4 is meant, as section 7 shows later).
3. **EXPLAIN BACK:** The WET pipeline (all stages but quality, on WET text) leaves 208,398 pages, 294.0M tokens. Some pages pass every rule and every dedup stage yet teach nothing (a cashback shop page) beside a page that does (a definition of "linear"); rules test form, not worth. The pipeline's seventh stage asks a model, a quality classifier, to score every page and keeps the top 10% (ranks 1 to 20,840). On WET text, sparrow trained on that top 10% did worse on held-out text than sparrow trained on the same number of random tokens from the same pages; the lesson builds a classifier, opens it, and tests why it lost.
4. **QUESTIONS:**
   - "the pipeline keeps the 10% of pages with the highest scores": why 10%, and not a score threshold? (Answered in section 5.)
   - "scored worse on held-out text than sparrow trained on the same number of tokens picked at random": is this a property of quality filtering, or of WET text, or of sparrow's size? (Section 8.)
   - "Both passed every rule of lesson 4": could a better rule have caught the cashback page (e.g. a share of button-like lines)?
5. **MISCONCEPTION:** That the lesson will conclude quality classifiers do not work; the surprise is stated before its conditions (WET text, 60M model, held-out text measure).
6. **FOLLOW:** 5

---

## 1. Quality classifier: how can a model score "good text"?

1. **LOST AT:** Main line, minor: "the smallest value the classifier prints, because the library adds 0.00001 to each probability it prints". Which library? fastText is not named until section 2, so "the library" has no referent yet. Also it raises a worry (is 0.636 also shifted by 0.00001?) the page does not settle. Nothing else stops the reader.
2. **UNEXPLAINED:** "the library"; "DCLM" / "DataComp for Language Models" (named, not said what it is: a benchmark, a team, a dataset?); "PageRank", "semantic deduplication" (only named in lesson 6's term list), "an embedding classifier", "AskLLM" (explained only in section 6's aside), "perplexity" in the At scale box (a list of rival filters, not needed for the main line).
3. **EXPLAIN BACK:** A quality classifier is trained to separate example texts of what you want (positives, labelled hq) from random pages of the pool you filter (negatives, labelled cc); no person labels a page, the pile does. Its score is P(hq | x) = σ(logit(x)), the probability the page belongs with the positives, and the pipeline keeps the pages whose scores are in the pool's top 10%. DCLM's classifier, the one the first pipeline uses, has about 200,000 positives (OH-2.5 chat questions with answers, and ELI5 Reddit answers) and about 200,000 random pages of DCLM's own filtered pool as negatives. It finds text like its positives, through any difference between the piles, not "good writing". At DCLM's 1B scale this filter gave Core 30.2 against 27.5 without a model filter. I could write all of this; how logit(x) is computed is deferred to section 2, as the page says.
4. **QUESTIONS:**
   - "Its positives are about 200,000 texts of two kinds: questions with answers written to train chat assistants ... and answers from Reddit's 'Explain Like I'm Five' forum": why would anyone choose chat data as the model of good pretraining text? No reason is given here (section 4 only shows it worked best).
   - "the classifier will be used on exactly these pages, so its negatives should look like what it will meet" (aside): but we use DCLM's classifier on our pool, not DCLM's. Does the mismatch matter? (Section 5 touches it.)
   - "Some negatives are good pages, so the labels are noisy by design": how much noise can the method take before it fails?
5. **MISCONCEPTION:** That P(hq) is "the probability the page is good"; section 5 corrects this, but a reader leaving section 1 likely reads 0.636 as "64% likely good".
6. **FOLLOW:** 4

---

## 2. fastText: how does a linear model read a page?

1. **LOST AT:** Main line, step 3: "The push is exact for two reasons: with two labels, the softmax equals the sigmoid of the difference of the two outputs, and fastText adds no bias term." "Exact" with respect to what? The claim it supports (the pushes sum exactly to the logit) only arrives in step 5 and in the paragraph after the list. The page has also not yet said that fastText's output is a softmax over the labels (that appears only in section 3's code, loss="softmax"). A reader can reconstruct it, but has to stop. A second, smaller stop: "plus an end mark </s>": why fastText appends one is never said, and it becomes important in section 6.
2. **UNEXPLAINED:** why "</s>" is added (and that it is one per line, which is why lines are joined); "softmax" as fastText's output (not yet stated); "k=2" in the code; why `text.replace("\n", " ")` is required (the step says lines are joined, not why); "2.4 GB" against the 2.0 GB of section 3 (different vocabularies, fine, but not said here); in the figure, "half of each word pair's it is in" is explained only by pointing at steps 3 and 4.
3. **EXPLAIN BACK:** The algorithm, as numbered steps:
   1. Join the page's lines with spaces; cut at spaces into words (no lowercasing, punctuation attached); add the end mark </s>. (Definition page: 159 words.)
   2. For each word in the 3,777,339-word vocabulary, look up its row of 100 numbers; words not in it add nothing (4 here).
   3. For each neighbouring pair (158 here), hash it to one of 2,000,000 buckets and look up that bucket's row; pairs are counted whether or not their words are in the vocabulary.
   4. Stored for each feature: its row. Its push = row · (w_hq − w_cc), one number; computed per feature, nothing kept after summing.
   5. logit = (sum of all pushes) / N, N = vocabulary words found plus all pairs (313): (−916.91 + 1,092.05) / 313 = 0.560.
   6. P(hq) = σ(logit) = 0.636; compare with the pool's top-10% cut (0.0146): kept.
   The quantity: the score is a mean of pushes, so length adds nothing by itself; pushes add exactly to the logit (checked to 0.000014 on 2,000 pages). Word rows, bucket rows and the two output rows are learned in training; how (the loss and its updates) I could not write from this section.
4. **QUESTIONS:**
   - "The strongest: the dash in the title, '–', at −479.8": one character outweighs half the page's words; is the classifier mostly reading typography? (Section 6 says yes, partly.)
   - "Because the score is a mean, length earns nothing by itself": but the end mark is one row divided by N, so short pages are weighted differently from long ones. Is that not a length effect? (Section 6 says it is, which reads as a contradiction with this sentence.)
   - "at the cost of unrelated pairs sharing a bucket" (aside): how often does a collision decide a page's fate?
5. **MISCONCEPTION:** That length never matters to the score ("length earns nothing by itself"), which section 6 then overturns twice (end mark for short pages, diluted clutter for long ones).
6. **FOLLOW:** 4

---

## 3. Training one on our pages

1. **LOST AT:** None in the main line. Small hitches: "without the system turns DCLM's copy kept": "system turns" is guessable only after the example "You are an AI assistant..." later in the section; and "two random picks would share about 5%, section 4" asks the reader to trust a number derived one section later.
2. **UNEXPLAINED:** "system turns" (until the example below); "minCount=1" in the code; "loss='softmax'" (fine for this reader, but not connected to step 3 of section 2); "Spearman" is glossed; "about 5%" (derived only in section 4).
3. **EXPLAIN BACK:** Procedure:
   1. Positives: 100,000 texts, half OH-2.5 conversations (user and assistant turns only), half ELI5 question plus one answer, labelled hq.
   2. Split the 208,398 pool pages at random into halves; take 100,000 of one half as negatives (cc).
   3. Write one line per example (label, space, text with lines joined), shuffle the 200,000 lines.
   4. Train with DCLM's settings (dim 100, lr 0.05, 5 epochs, word pairs, 2M buckets): 43 s on 6 threads.
   5. Score the other half (26 s for 104,457 pages); swap halves and repeat, so no page is scored by a model that saw it as a negative (cross-fitting; else memorised negatives score low).
   6. Rank all pages by their out-of-half scores in one list (the scales agree: 10.0% of each half lands in the top 10%) and keep from the top.
   Ours agrees with DCLM's only in part: Spearman 0.78, 33% overlap of the top-10% sets, because both piles differ (WET negatives, fewer positives, no system turns).
4. **QUESTIONS:**
   - "with DCLM's recipe ... without the system turns DCLM's copy kept": if the aim was DCLM's recipe, why drop the system turns (and the top-rated-answer choice)? Deliberate or forced by the download?
   - "33% are in both": which of the two is closer to "right", or is there no right?
   - "The two classifiers of one set of positives rank pages slightly differently; that is part of the noise of the method" (aside): how large is that noise, compared with the 33% overlap?
5. **MISCONCEPTION:** That our classifier is a faithful replica of DCLM's, so its picks should behave the same; the page says otherwise, but the phrase "with DCLM's recipe" invites it.
6. **FOLLOW:** 5

---

## 4. Positives: who decides what "good" means?

1. **LOST AT:** None.
2. **UNEXPLAINED:** "OpenWebText2" is glossed; "the November 2023 dump" (of Wikipedia, clear); why the 3,000 lesson-2 articles were left out (contamination of the evaluation set is the obvious reason, but unstated); ".io (mostly software)" is glossed.
3. **EXPLAIN BACK:** The positives are the classifier's whole definition of good: change them and the same recipe keeps different pages. In DCLM's 7B test (only the positives changed, top 10% kept), OH-2.5 + ELI5 gave Core 41.0, GPT-3's mix 37.5, Wikipedia 35.7, OpenWebText2 34.7. On our pages, a Wikipedia-positives classifier sharing our negatives has rank correlation 0.57 with ours and 25% overlap of top-10% sets (random would be about 5%: 1% in both out of 19% in either); with DCLM's, 12%. They keep different sites: Wikipedia's keeps 28% of .gov and 20% of .edu, DCLM's 4.5% of each; on .io the reverse. What makes positives good is what their look-alikes teach, which only training measures.
4. **QUESTIONS:**
   - "It is good text, and in DCLM's test it was one of the worst positives at 7B": why? The page states the result and the principle, but gives no reason why chat answers make better look-alikes than encyclopedia text.
   - "OH-2.5, ELI5, UltraChat-200k and WildChat-1M" (Olmo 3 aside): did widening the positives help, or is it just a choice?
   - "Whoever picks the examples picks the data": then is there any principled way to pick positives, other than training a model on each?
5. **MISCONCEPTION:** That Wikipedia text itself is low quality, or that a 25% overlap means one classifier is broken; the point is that each defines its own "good".
6. **FOLLOW:** 5

---

## 5. Keep rate: where do we cut?

1. **LOST AT:** None in the main line. A small stop: "On our WET pages it keeps 9.0% (18,745 pages) ... A cut keeps whatever share of a pool sits above it, and these pools differ from DCLM's." 9.0% against DCLM's 10% looks like near agreement, so "these pools differ" seems to be argued mostly from the extracted file's 22%; the menu-word explanation then explains why WET is lower than extracted, not why both differ from DCLM's. The reader can follow but the argument is uneven. In the Olmo 3 aside: "drops the bottom of each topic": how pages get topics is not said.
2. **UNEXPLAINED:** "snapshots" (presumably crawls); "a model that needs more" (how much does a model need?); "topic" in the Olmo 3 aside; "Nemotron-CC" appears in the Sources with no mention in the text.
3. **EXPLAIN BACK:** The keep rate is the share of the pool kept; the cut is the score of the last page kept, read off the pool's own scores. A fixed score like 0.5 is meaningless: the classifier was trained on a 50/50 mix, half our pages score under 0.00015, only 1% reach 0.5. DCLM's published cut 0.018112 kept 10% of its pool, 9.0% of our WET pages and 22% of one extracted file, partly because WET keeps menu words pushed toward cc; so our cut is 0.0146 for our top 10%. Kept pages are long (median 1,500 against 839 tokens), so the top 10% of pages holds 18.2% of the tokens; recipes are compared at equal tokens. DCLM found stricter better at 7B (10%: 41.0, 15%: 39.8, 20%: 38.7), but a strict cut leaves too few tokens for large models, which must repeat them.
4. **QUESTIONS:**
   - "stricter was better": does that continue below 10% (5%, 1%), and where does it turn?
   - "a model that needs more must repeat them": is repeating them worse than keeping a looser cut? (Section 8's repetition hypothesis returns to this, but here it is left as a fact without its consequence.)
   - "The pages a classifier likes are long": is that the classifier's taste or the positives' length? (Section 6 partly answers.)
5. **MISCONCEPTION:** That the cut is a calibrated "probably good" threshold; the Check yourself box corrects it, but it is closed.
6. **FOLLOW:** 4

---

## 6. Classifier bias: what does a high score really reward?

1. **LOST AT:** Main line: "Yet its kept pages are long (median 1,366 tokens against the pool's 839; DCLM's top 10%: 1,500, section 5)." The paragraph first says the end mark favours short pages, then that kept pages are long, then explains long pages by diluted clutter, then gives three bands (28% over 3,200, 11% under 200, 6 to 8% between). The conclusion, that both ends are kept more and the middle less (a U shape), is never stated in the main line; the reader must assemble it, and the Summary table ("very short texts and long ones") is the first place it is said. The dilution argument also silently assumes that a long page's other words are on balance neutral or positive, otherwise dilution would not lift it. And it collides with section 2's "length earns nothing by itself".
2. **UNEXPLAINED:** "fixed push" (meaning a word that appears a fixed number of times per page whatever its length; guessable); "U+2014" (fine); why DCLM's punishes 2012 and 2017 rather than recent years (the reader must infer DCLM's pool is from older crawls); "keep set" in the spelling test (which cut, which classifier?); in the people aside, "Core about 28.5, against over 31 for several fastText filters": section 1 said DCLM's filter scored 30.2 and was the best in Table 4, so "over 31" looks inconsistent unless a different table or model size is meant, which is not said; "R²" across what (filters?).
3. **EXPLAIN BACK:** Classifier bias is everything a classifier rewards or punishes beyond what its makers meant, coming from every difference between the piles; a linear model's pushes can be read directly. DCLM's rewards chat-answer shape (code block start, "Why", "Answer:", "Edit:") and punishes page furniture, typographic punctuation and years its negatives contain. Ours, trained against WET pages, punishes WET clutter ("©", "2024", "Skip"), and its strongest positive is the end mark, which favours short pages because its push is divided by N; long pages escape the 1 to 2 clutter words for the same reason; it keeps 28% of pages over 3,200 tokens, 11% under 200, 6 to 8% between. The Wikipedia one rewards encyclopedia style and punishes "you", "we". DCLM's keeps .uk, .au, .nz pages at about half the .com rate (spelling explains little); and people's agreement with a filter does not predict which trains best (aside). I could write the length effect only by assembling it myself.
4. **QUESTIONS:**
   - "Yet its kept pages are long": so does the classifier prefer short pages or long ones? The page never says "both ends" in the main line.
   - "That is a disparity; its causes, beyond spelling, we did not separate": what else could it be (topics, sites, clutter)? Is it harmful for the model?
   - "a page shaped like questions with answers scores near the top, whatever it is about": can a site game this, and does anyone guard against it?
5. **MISCONCEPTION:** That the classifier simply prefers short pages (from the end mark) or simply prefers long ones (from the medians); the true pattern (both ends over the middle) is easy to miss.
6. **FOLLOW:** 3

---

## 7. Random control: did the quality stage help sparrow?

1. **LOST AT:** None in the main line. The table is dense but every column is defined just before it, and the gaps can be checked from the numbers given.
2. **UNEXPLAINED:** how a single recipe's seed spread is computed from two seeds (lesson 2's summary names it, not its formula); why PIQA and SciQ use their raw pooled spread (because it is above the floor, inferable from the rule); "the four seeds do not overlap" (meaning the four dots, two per recipe; clear from the chart caption).
3. **EXPLAIN BACK:** A random control is a recipe of the same tokens drawn at random from the pages the filter chose from; a filter helps only if it beats its control at the same compute. Here the top 10% (53.6M tokens, read 2.985 times) and a random 38,260-page control of the same tokens and repeats differ only in which pages. Verdicts: gap divided by the pooled spread (square root of the mean of the two squared seed spreads, never below FineWeb's three-seed floor), under 3 is cannot tell. The quality pick is worse on C4 by 0.092 bits per byte (8.0 spreads), worse on Wikipedia and FineWeb-Edu, better on ARC-Easy (3.6), cannot tell on the rest. The control equals all pages read 0.54 times, so repetition alone does not explain the loss.
4. **QUESTIONS:**
   - "HellaSwag, ARC-Easy and PIQA sit near chance at sparrow's size": then how much weight should the ARC-Easy "better" carry?
   - "Those runs were 23 times larger than sparrow in weights and 180 times longer in tokens, and were judged on 22 tasks, not on held-out text" (aside): which of the two differences (size or measure) is the likelier reason the results point opposite ways?
   - "It is also worse on both contrast sets, even educational FineWeb-Edu": is C4, itself web text, a judge that favours random web pages by construction?
5. **MISCONCEPTION:** That quality filtering harms models in general, rather than "on WET text, at 60M weights and 160M tokens, measured by held-out bits per byte".
6. **FOLLOW:** 4

---

## 8. Why did the quality pick lose?

1. **LOST AT:** Main line: "A 'top pages' recipe takes a classifier's best pages up to the 53.6M tokens of the 10% random control (C4 1.446 and 1.431)." The parenthesis reads as the top-pages recipe's scores; it is in fact the random control's two seeds (they average to section 7's 1.439). Then in explanation 2: "Our two picks cannot be told apart (1.0 spreads)": the page does not say what explanation 2 predicts for this comparison (that the OH-2.5 + ELI5 pick should beat the Wikipedia pick on OH-like text), so the reader must work out why "cannot tell" weighs against it; and the comparison that matters (top 10% against the 10% control on this set) is missing with no reason given ("the 10% control was never measured here").
2. **UNEXPLAINED:** whose seeds "C4 1.446 and 1.431" are; how "3.2 spreads, worse (seeds far apart)" is computed (the raw pooled spread replacing the floor is implied, not shown); why the 10% control and DCLM's top 10% were not measured on the positives-like set while the 30% pair was; "7 times smaller and 50 times shorter" (against DCLM's 412M run) beside section 7's "23 times ... 180 times" (against the 1B run): two different reference runs, not flagged; "RefinedWeb" (a name from lesson 4); "Table 33".
3. **EXPLAIN BACK:** Six explanations for the 8.0-spread loss, each tested by changing one thing at 160M tokens:
   1. Positives: our Wikipedia and OH-2.5 + ELI5 classifiers' picks also lose to the control (6.1 and 3.2 spreads): ruled out as the fix.
   2. Evaluation text: on held-out OH-2.5/ELI5 texts our two picks cannot be told apart and DCLM's top 30% equals random 30%; no 10% control there: weak.
   3. Cut: DCLM's top 30% loses to random 30% by only 0.022 (one seed), but at 1.08 epochs, so cut and repeats changed together.
   4. Repetition: repeats alone do not explain it (control equals all pages), but a narrow pick may wear out faster; tangled with 3.
   5. Extracted text: pending until the world finishes extracting.
   6. sparrow's size: DCLM saw gains at 412M and 1B; cannot be tested here.
   What I could not write: why the evaluation-text test compares the two picks with each other, and what result would have supported explanation 2.
4. **QUESTIONS:**
   - "the 10% control was never measured here": why not, when the 30% pair was? Could it be measured without a GPU (it only needs evaluation of existing checkpoints)?
   - "a looser cut seems to lose less": is there any cut at which the pick beats random on C4 for sparrow, or does it only approach it?
   - "DCLM-Baseline beats RefinedWeb even at 412M weights": does that isolate the classifier, or do DCLM-Baseline and RefinedWeb differ in other stages too?
5. **MISCONCEPTION:** That explanation 1 being "ruled out" means the positives do not matter; it means changing them did not rescue the pick here, while section 4 showed they change which pages are kept.
6. **FOLLOW:** 3

---

## Summary for later

Consistent with the sections, with one overreach: "keeps British domains at half the rate" is DCLM's classifier only (ours keep .uk at 6.4% and 7.5%, not half of 10%). The table's "very short texts and long ones" is the clearest statement of the length effect anywhere in the lesson, and should appear in section 6's main line.

---

## The three places most likely to make a newcomer give up

1. **Section 6, the end-mark and length paragraph** ("Its strongest positive feature is the end mark </s> ... 6 to 8% from 200 to 1,600"): two opposite mechanisms, an unstated U-shaped conclusion, an unstated assumption about the rest of a long page's words, and a direct clash with section 2's "length earns nothing by itself".
2. **Section 8, explanation 2 and the line before it**: "(C4 1.446 and 1.431)" reads as the top-pages recipe's scores; the test's logic (what the hypothesis predicts for the two picks) is not stated; the key 10% comparison is missing without a reason.
3. **Section 2, step 3** ("The push is exact for two reasons: with two labels, the softmax equals the sigmoid ..."): "exact" refers forward to a claim not yet made, and the softmax output has not been introduced; together with pushes in the hundreds against a logit of 0.56, this is where the arithmetic stops feeling solid.

## The single change that would help most

Rewrite section 6's length paragraph as a stated U shape: one sentence of conclusion first ("our classifier keeps very short and very long pages more than middle-length ones"), then the two mechanisms as two short labelled points (the end mark's +964 divided by N lifts short pages; the 1 to 2 clutter words' pull divided by N fades on long pages), then the three bands as a small table or chart; and change section 2's "length earns nothing by itself" to say that repeating content earns nothing, while fixed once-per-page features make the score depend on length (section 6).
