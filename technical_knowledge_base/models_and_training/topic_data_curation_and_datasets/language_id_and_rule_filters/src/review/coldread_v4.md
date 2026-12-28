# Cold read, lesson 4 (text_v4), as a newcomer learner

Reader: ML engineer, PyTorch daily, knows only the summaries of lessons 0 to 3 about data curation.

---

## Opening: "Millions of pages of text: which ones should a model read?" (with the figure "Four pages after extraction")

1. LOST AT: None (main line). The recap of lessons 2 and 3 matches the summaries; the 45% is stated plainly.
2. UNEXPLAINED: "some simple hand-written tests" is fine as a teaser. "a language identifier's top guess (the language it rates most likely; section 1)" is defined in a clause. Nothing missing.
3. EXPLAIN BACK: Extraction (lesson 3) keeps a page's main text, but that text is not always good: a "JavaScript must be enabled" line, PHP code, a cookie notice in two languages. Of 1,077,103 pages with text in WARCs 0 to 40, only 45% have English as the language identifier's top guess, and even English pages include log-in screens and link lists. Large English datasets start cleaning the same cheap way: keep English pages, then drop pages that fail simple hand-written tests. The lesson asks which tests remove junk and what good text they remove with it. Nothing missing here.
4. QUESTIONS:
   - "Every large English dataset starts its cleaning the same cheap way": cheap compared with what? (The later lesson 7 quality stage is hinted only in section 8.)
   - "In the 41 WARC files extracted when this lesson was built (files 0 to 40)": why 41 and not the full pool of 200? Do the numbers change with more files?
5. MISCONCEPTION: That after extraction plus language ID, what is left is "good text"; or that "English" and "good" are the same filter.
6. FOLLOW: 5

---

## 1. Language identification: which language is this page in?

1. LOST AT: None in the main line. The nearest stumble is "the JavaScript line gives few pieces" (main line): the page never says what few pieces does to the score (less sure? spread over languages?); the reader must guess that fewer pieces means a noisier average.
2. UNEXPLAINED: "fastText" (used as a name; the five steps then explain what it does, so acceptable); "Tatoeba", "SETimes" (training corpora, names only); "hash" / "hashed" (general CS term, fine for this reader); "hierarchical softmax" is explained in the aside; in the figure caption "section 2's threshold" is a forward reference.
3. EXPLAIN BACK: Language ID gives a probability per language for a page; the pipeline keeps the English one (the English score) and the top guess. lid.176's loop per page:
   1. Replace every line break by a space (the page becomes one line).
   2. Split at spaces; wrap each word in "<" and ">", cut it into all character pieces of 2 to 4 characters; a vocabulary word (one of 40,010 seen at least 1,000 times in training) also keeps itself as one piece.
   3. Look up each piece's learned row of 16 numbers (40,010 word rows plus 2,000,000 rows that pieces share through a hash, so collisions blur a little).
   4. Average all rows into one 16-number vector for the page (word order is discarded here).
   5. A linear layer gives 176 scores; a softmax (in fact a hierarchical one, a binary tree of left-or-right choices) gives probabilities summing to 1.
   So the score measures how much the bag of pieces looks like a language, not page quality: code or a second language lowers it, fluent spam scores high. I could not write: why line breaks must become spaces, and why few pieces gives a low or uncertain score.
4. QUESTIONS:
   - "Turn every line break into a space, so the page is one line of words." Why is this needed? Does the classifier only read one line?
   - "the JavaScript line gives few pieces": does a short page get a low English score, a high one, or just an unreliable one?
   - "It is small and fast because it never reads word order." How much accuracy does that cost, and on which pages (the two-language ones of section 2?)
5. MISCONCEPTION: That the English score is a confidence in page quality (the page warns against it), or, less flagged, that a page in two languages gets two high scores rather than probability split between them.
6. FOLLOW: 5

---

## 2. Language threshold: how sure must the model be?

1. LOST AT: Main line none; but a contradiction in the optional "Check yourself: raise the threshold to 0.9?" aside: "Raising the threshold from 0.65 to 0.9 removes 178,509 more pages." That is 44% of the 402,084 kept pages lying between 0.65 and 0.9, while the main line said "most sit near 0 (another language) or near 1 (plainly English), with a thin band in between" (the band below 0.65 is 78,275 pages). A reader who does the division stops: is the band thin or not? Either "near 1" needs to mean "above 0.65" or the count needs a word of context.
2. UNEXPLAINED: "TII", "Falcon models" (names only); "langdetect" (only "another identifier"); "the address block list (section 3)" (forward reference, but lesson 1's URL filter is known); "Wilson's interval" is given a clause, fine; "Qwen2.5-7B-Instruct" (a model name, fine).
3. EXPLAIN BACK: The language threshold is the English score a page must exceed to be kept: FineWeb keeps pages scoring above 0.65, whatever the top guess. Of 1,077,103 pages, 480,359 have English as top guess; 402,084 score above 0.65 and are kept; 78,275 English-top-guess pages at 0.65 or below are removed. These are shorter at the median (605 against 920 characters) but hold 31% of the top-guess-English tokens. A wrong drop is a removed page worth training on, a right drop a removed junk page; the labeller (a local Qwen 7B model, evidence not truth) found 3 of 80 removed band pages GOOD (4%, 1 to 11%), all mixing English with another language. 0.65 is RefinedWeb's choice kept by FineWeb; others use 0.5 or 0.3. Nothing missing in the calculation.
4. QUESTIONS:
   - "Raising the threshold from 0.65 to 0.9 removes 178,509 more pages." How does that fit "a thin band in between"? Is the answer ("lists, tables, code, formulas, mixed languages") measured or only expected?
   - "RefinedWeb ... chose it for lid.176 because pages below it 'usually correspond to pages without any natural text'." Was 0.65 ever tested by training, or only by reading?
   - "Of 80 random pages of the removed band it called 3 GOOD": the band's mean page is far longer than a kept page (112M tokens over 78,275 pages against 252M over 402,084); are the long band pages the GOOD ones, and does a 4% page share hide a larger token share?
5. MISCONCEPTION: That the threshold mainly separates English from other languages, so 0.65 versus 0.9 hardly matters; or that the band below 0.65 is "small" when it holds 31% of the English-guess tokens.
6. FOLLOW: 5

---

## 3. Rule filter: a statistic, a threshold, a verdict

1. LOST AT: None in the main line. Minor: "The Pipeline lab tab, an interactive pipeline on one WARC kept from the old version of lesson 3's page" (main line): the reader does not know there was an old version of lesson 3's page.
2. UNEXPLAINED: "datatrove" is given a clause; the intervals in the table "(13 to 30%)" are not called 95% intervals here (section 2 did); "Advanced, A1", "A3" refer to tabs the reader has not seen; "a banned word" (which list?).
3. EXPLAIN BACK: A rule filter computes one statistic of a page or line, compares it with a threshold and removes the page (or line) if it fails; the language threshold and the URL filter (4.6 million blocked domains or banned words, 10,322 pages here) are rules too. After language ID, FineWeb runs four families in order (Gopher repetition, Gopher quality, C4 line rules, FineWeb's rules) and the first failing rule takes the page; C4 edits lines first, and FineWeb's rules read the edited text. On 402,084 English pages the chain keeps 36.7% of pages but 44.9% of tokens, because removed pages are mostly short; each family's row counts only pages it removes first. A rule is judged by its wrong drops (labeller's GOOD share of 80 removed pages: 20%, 38%, 59%, 43%), and only training says whether sparrow gains. Nothing missing.
4. QUESTIONS:
   - "the first rule that fails removes the page": does the order change which pages are finally kept, or only which row they are counted in? (C4 edits text before FineWeb's rules read it, so it seems the order can change the final set; the page does not say.)
   - "C4 line rules (pages) ... 59% (48 to 69%)": if more than half its drops are good, why does FineWeb keep the family? (Section 5 partly answers.)
   - "kept by all four ... 24% JUNK": a quarter of what survives is still junk; is that what lesson 7's quality stage is for?
5. MISCONCEPTION: That each family's row is what that family removes on its own (the Check yourself corrects it, but only in an aside), or that a family with a high wrong-drop share must hurt the model.
6. FOLLOW: 5

---

## 4. Gopher rules: does the page repeat itself, and does it look like prose?

1. LOST AT: Main line, the rule table, row "repeated 5- to 10-word sequences: share of characters in sequences that repeat one seen earlier in the page". The reader has to guess whether the first occurrence counts, and whether overlapping sequences are counted once. Also "top 2-, 3-, 4-word sequence: characters of the most frequent sequence times its count": characters of one occurrence times the count, I guess. Computable only by guessing.
2. UNEXPLAINED: "bullet" (which characters count as a bullet?); "'#' per word; '...' per word" (one threshold, 0.1, for both?); why the thresholds fall with sequence length (0.20, 0.18, 0.16; 0.15 to 0.10); "MassiveWeb" in the aside (defined there); "case-sensitive, so 'The' does not count" (stated, but why is that the design?).
3. EXPLAIN BACK: Gopher's rules come from DeepMind's MassiveText (2021), in two families. Repetition removes a page whose duplicate paragraphs or lines exceed 30% of paragraphs or lines (or 20% of characters), whose most frequent 2-, 3- or 4-word sequence (its characters times its count, over the page's characters) exceeds 0.20, 0.18, 0.16, or whose characters in repeated 5- to 10-word sequences exceed 0.15 down to 0.10. Quality removes pages with fewer than 50 or more than 100,000 words, mean word length outside 3 to 10, too many "#" or "...", mostly bullet lines or many lines ending "...", under 80% of words containing a letter (numbers and punctuation count as words), or fewer than 2 of eight common words. Examples: a shop page with 36% duplicate lines (right drop), a password guide at 15.1% repeated 5-word characters (wrong drop), a menu at 79.5% words with letters (right drop), an API guide at 49.1% (wrong drop). Alone after language ID, repetition removes 24.6% of pages, quality 44.7% of pages but 32.7% of tokens (its drops are short). I could not write the repeated-sequence statistic exactly (first copy counted? overlaps?), and the page says Gopher never explained its thresholds.
4. QUESTIONS:
   - "Gopher's paper calls them simple, easily understood heuristics and does not say how it chose them": then why do RefinedWeb, FineWeb, Dolma and DCLM all keep these exact thresholds? Has anyone tested them by training?
   - "> 0.20, 0.18, 0.16": why does the limit fall as sequences get longer?
   - "case-sensitive, so 'The' does not count": a page whose only "the" is capitalised at sentence starts could fail; is this a deliberate choice or an accident of the code?
5. MISCONCEPTION: That Gopher "quality" judges content quality; it judges format (word shapes, letters, length), which is why code-heavy guides and repeated instructions are dropped.
6. FOLLOW: 4

---

## 5. C4 line rules: delete the junk lines, keep the rest

1. LOST AT: None stopping; small stumble at the table header "datatrove, as FineWeb ran it (blank: same as Google; 'swapped': it exchanged the paper's two numbers, 5 and 3)" (main line), which needs a second reading. Also "Braces remove only 829 pages here, though" (main line): "here" is unclear, first-in-chain or alone? Since Gopher runs first, the reader wonders whether most code pages were already gone.
2. UNEXPLAINED: "NLTK's sentence splitter", "spaCy's splitter" (names only; a Python user may know them); "filter_no_terminal_punct=False" (a code flag, fine); "the 2019-18 crawl" (a crawl name, inferable).
3. EXPLAIN BACK: C4's rules (Google, T5 paper, 2019) mostly delete lines: short lines (under 5 words in Google's code, under 3 in datatrove), lines containing "javascript", lines with cookie or privacy phrases. A page is removed if it contains "lorem ipsum" or "{" in a kept line, or has too few sentences left (3 in Google's, 5 in datatrove's). It is the first family that edits a page; sparrow trains on the edited text. Here C4 removes 20,217 pages first in the chain, 19,117 for too few sentences, and 59% of its drops are GOOD; "{" removes every page with code or LaTeX (only 829 here). The terminal-punctuation line rule (delete lines not ending in . ? ! ") was C4's best but most costly rule in FineWeb's tests (30% of tokens), so FineWeb switched it off; here alone it deletes 41% of tokens and empties 20% of pages. I could write it all; the order of operations inside C4 (lines deleted first, then sentences counted on what is left) is implied by "fewer than 3 left".
4. QUESTIONS:
   - "The labeller called 59% of them GOOD, the highest share of the four families." Then why did FineWeb keep the sentence rule and the "{" rule? Were they tested by training?
   - "it was the C4 rule with the largest gain and the most expensive": if it gave the largest gain, why was cost (30% of tokens) enough to drop it? (Answered only in section 8's Check yourself; a pointer here would help.)
   - "19,117 of those have fewer than 5 sentences": how many of them would survive with the paper's 3? (Answered in section 7; a forward pointer would help.)
5. MISCONCEPTION: That C4's rules as FineWeb ran them are C4's rules as published (numbers swapped, one rule off, bad words not implemented).
6. FOLLOW: 4

---

## 6. FineWeb's rules: how do you invent a rule?

1. LOST AT: Main line, "Version B also had every page that appears again in any later crawl removed, which left about 10% of it." "Appears again" (same address? same text? near-same?) is not explained; removing copies is lessons 5 and 6. The reader can follow the idea loosely but must guess what was removed. Second, small: the definition says "fewer than 12% of its lines end in punctuation" and "67% of its lines are 30 characters or shorter", but the next paragraph says "12% or fewer" and "67% or more of lines under 30 characters"; the boundaries differ and section 7 does not list them among the differences.
2. UNEXPLAINED: "2013-48", "2015-22" (crawl names, inferable); "raised the average benchmark score by about 1%" (absolute points or relative?); "Figure 8" in Sources; "line breaks per word" is explained by the 0.3 example only.
3. EXPLAIN BACK: FineWeb's page rules remove a page when under 12% of lines end in punctuation, over 1% of characters are in duplicated lines, over 67% of lines are 30 characters or shorter, or (code only) over 0.3 line breaks per word. The method:
   1. Take a set known to be better and a set known to be worse (FineWeb: crawl 2013-48 deduplicated within itself, A, against a version also stripped of pages seen in later crawls, B, about 10%; models trained on A did better).
   2. For each of more than 50 statistics, draw its histogram on both sets; keep those that differ most (16 candidates).
   3. Put the threshold at the edge of the range where worse pages pile up and better ones are rare.
   4. Count what the rule removes (pages, tokens, wrong drops).
   5. Train with and without it at fixed compute; keep it only if the model gains (three survived; together about 22% of tokens, about 1% better benchmark average).
   On our pool: 798 pages that passed Gopher and C4, labelled 588 GOOD and 210 JUNK; line breaks per word separates best (1% of GOOD at 0.1 or more against 29% of JUNK); a cut at 0.1 removes 60 JUNK and 6 GOOD, but it is flattered because chosen on these pages and untested by training. I could not write how B was made precisely ("appears again").
4. QUESTIONS:
   - "Version B also had every page that appears again in any later crawl removed": is the "better" set all of A (which contains B), or the 90% that B lost? The Sources say global dedup kept 10% "of worse quality than what it removed", which reads like the removed part.
   - "FineWeb's code cuts at 0.3, where almost no page lies above it": if the fourth rule catches almost nothing, why is it in the code but not the paper?
   - "Together they removed about 22% of the tokens and raised the average benchmark score by about 1%": is 1% beyond seed noise, by lesson 2's 3-spread rule?
5. MISCONCEPTION: That a histogram separation is enough to adopt a rule (step 5, training, is the real test, and our own rule skips it); or that the labeller's GOOD/JUNK is the same kind of evidence as FineWeb's A/B (an aside warns it is weaker and partly circular).
6. FOLLOW: 4

---

## 7. Paper numbers and library defaults: which numbers ran?

1. LOST AT: Main line, "But FineWeb's blog gives this share's average over all pages of its 2013-48 and 2015-22 versions as 0.0053 to 0.011: a typical page is near 0.01, so a cut at 0.1 could catch only a few pages". An average near 0.01 does not by itself say how many pages lie above 0.1 (the distribution could be skewed); the reader must accept the step or work a bound out alone (at most about 5 to 11% of pages by Markov's inequality, which does not obviously rule out 12.47% of tokens). Then "The code's 0.01 is what can remove 12.47%" gives no number on our pages to show it.
2. UNEXPLAINED: "a float equal to the threshold" (fine); "the 154 extra pages that 0.1 would keep (one WARC)" (which WARC, which lab: it points to a tab the reader has not opened).
3. EXPLAIN BACK: Pipelines are built from a library's example script, whose defaults can differ from the paper. Four differences in datatrove: C4's sentence and word minimums are swapped (5 and 3 against 3 and 5), so of 195,749 pages reaching C4 the paper keeps 187,068 and the code 175,532; FineWeb's duplicated-line rule cuts at 0.01 in the code against 0.1 in the paper, and 0.1 would keep 8,674 of the 9,593 pages 0.01 removes; the language score is "above" against "at least" 0.65, which never mattered here; datatrove adds the apostrophe as an end mark, irrelevant because the rule is off. The paper's 0.1 is very likely a typo: pages average near 0.01 on this statistic, so only 0.01 could remove 12.47% of tokens, and none of 154 pages that 0.1 would keep appear in FineWeb's published rows. I could not write the token share 0.01 removes on our pages.
4. QUESTIONS:
   - "a typical page is near 0.01, so a cut at 0.1 could catch only a few pages": how few? Could 12.47% of tokens still lie above 0.1 if long pages repeat lines more?
   - "the two numbers swapped": was the swap deliberate (FineWeb tested it) or a bug that FineWeb simply ran?
   - "C4: sentences per page, words per line": the swap removes 11,536 more pages than the paper's numbers; how many of those are GOOD, given section 5's 59%?
5. MISCONCEPTION: That reproducing a dataset means reading its paper; the lesson says the code that ran is the truth, but a reader may also take "the code" as always right and the paper as always wrong.
6. FOLLOW: 4

---

## 8. Rule-family ablation: what does each family buy sparrow?

1. LOST AT: Main line, "The families, one by one (one seed each for Gopher and C4: values only): each step is on top of the earlier ones, so it measures what that family adds, not the family alone." The paragraph announces a reading of the family steps and then gives none: the reader expects a sentence like "Gopher takes C4 from about 1.55 to 1.405; C4 adds almost nothing; FineWeb's rules ..." and has to read the table alone. Also earlier, "then its duplicate removal (exact and MinHash, lessons 5 and 6)": MinHash is a name only, acceptable as a black box, but the reason for including deduplication in a rules ablation is not given.
2. UNEXPLAINED: "MinHash"; "pooled seed spread" (term from lesson 2, but how two seeds' values become 0.0228 is not shown: I could reproduce it only by guessing standard deviations); "a two-seed spread is good only to a factor of about 2" (stated without reason); "8 evaluations" (Sources); "MMLU" is defined in the aside; "jusText" defined in a clause.
3. EXPLAIN BACK: A rule-family ablation is lesson 2's data ablation with families switched on one after another (same pipeline, same sparrow, 160M tokens). Six recipes from 41 WARCs, each ending with deduplication (so counts are lower: language ID only keeps 345,963 pages, 235.4M tokens; all rules 137,878 pages, 109.3M tokens; times read = 160M over the recipe's tokens). The verdict: gap between two recipes' means divided by their pooled seed spread, never less than the noise floor (FineWeb's three-seed spread); 3 or more is real, under 3 "cannot tell". Language ID only against all rules: C4 bits per byte 1.550 against 1.391, -0.159, 7.0 spreads, all rules better; PIQA 4.5 and SciQ 3.2 better; HellaSwag 2.7 and ARC-Easy 2.1 cannot tell. Language ID's own gain (2.150 to 1.550; SciQ below chance without it) is tangled with English measures (75% of tokens not English); terminal punctuation alone matches Gopher on C4 (1.405) but C4's reference was cut by that rule. Removing good pages can still help at fixed tokens because sparrow reads a replacement page; the cost appears when data must be repeated. I could not write how the pooled spread is computed from two seeds, nor why it is good only to a factor of 2.
4. QUESTIONS:
   - "a two-seed spread is good only to a factor of about 2": then is SciQ at 3.2 spreads really "all rules better"? If the spread were 1.5 times larger it would be "cannot tell".
   - "then its duplicate removal (exact and MinHash, lessons 5 and 6)": why deduplicate in an ablation about rules? Does dedup remove more from some recipes than others, and so change how often each is read?
   - "Single runs suggest most of the gain comes with Gopher's rules": all rules (mean 1.391) is better than Gopher alone (1.405) by only 0.014, near the 0.0114 floor; is FineWeb's family adding anything for sparrow, given its 43% wrong drops?
5. MISCONCEPTION: That "all rules better" means every family helps, or that reading the data 1.46 times was an advantage (it is a handicap the winner overcame); also that SciQ below chance with no language ID is a verdict, when it is one seed.
6. FOLLOW: 4

---

## Summary for later

1. LOST AT: None. Everything restates the sections; "exact copies are still 4.2% of the English pages left" is new but clear.
2. UNEXPLAINED: "library default" appears in New terms but was never named as a term in section 7 (only described).
3. EXPLAIN BACK: The lesson traced a page through language ID (lid.176, average of character pieces, English score above 0.65) and four rule families in FineWeb's order, each judged by its wrong drops and tokens, not its volume. Gopher removes repetitive and non-prose pages, C4 edits lines and drops pages with braces or few sentences, FineWeb's rules came from histograms of better against worse data and training. All rules together beat language ID alone on C4 by 7.0 spreads at 160M tokens; one seed per step cannot say which family brings it. Next: rules cannot see copies across pages, so lesson 5 covers exact deduplication.
4. QUESTIONS:
   - "terminal punctuation alone would empty 20% of the English pages (18% of those GOOD)": with a lower wrong-drop share than any chained family, why is it the one FineWeb dropped? (Budget answer is in an aside of section 8.)
   - "after all the rules, exact copies are still 4.2% of the English pages left": 4.2% of pages or of tokens, and is that much?
5. MISCONCEPTION: That the wrong-drop table ranks families from best to worst; it says nothing about what sparrow gains.
6. FOLLOW: 5

---

## The three places most likely to make a newcomer give up

1. Section 4, the Gopher rule table: ten rules with thresholds and no reason for any of them, some statistics ambiguous (does the first copy of a repeated sequence count? what is a bullet? why do limits fall with length?). It reads as a wall of numbers to memorise, the opposite of the lesson's aim.
2. Section 8, three tables of numbers (recipes, results, verdicts) followed by a "families one by one" paragraph that promises a reading of the Gopher and C4 steps and gives none; plus the factor-of-2 caveat that makes the reader doubt the SciQ verdict without guidance.
3. Section 6, the histogram method: it rests on two versions of a 2013 crawl built by a deduplication the reader has not met ("appears again in any later crawl"), it is unclear whether "better" is all of A or what B lost, and the boundaries of the three rules change between two paragraphs. Close behind: section 2's "thin band" claim against the 178,509 pages between 0.65 and 0.9, which a careful reader will notice and distrust.

## The single change that would help most

In section 4, add a "Catches" column to the Gopher table (one short phrase per rule: "link lists and menus", "pages of numbers", "keyword spam", etc.) and say which two or three rules fire most here, moving the rest to Advanced A1; the reader then reads the table as a list of junk types rather than a list of thresholds.
