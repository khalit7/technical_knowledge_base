# Cold read, lesson 4 (text_v2): "Millions of pages of text: which ones should a model read?"

Reader: an ML engineer who knows only lessons 0 to 3's summaries about data. Asides are judged separately from the main line.

---

## Opening (Where we are, The problem, core ideas)

1. LOST AT: None in the main line. The recap of lessons 2 and 3 is enough, and "language identifier" is sent forward to section 1.
2. UNEXPLAINED: "Gopher rules", "C4 line rules" (in the core-idea list, names only; section 4 and 5 explain them); "invent a test as FineWeb did"; why 41 WARC files (0 to 40) and not the pool's 200.
3. EXPLAIN BACK: Extraction keeps text but not good text: four example pages (a blog post, a "JavaScript must be enabled" line, a PHP note, a German and English cookie notice) show the range. Of 1,077,103 pages with text in WARCs 0 to 40, a language identifier's top guess is English for only 45%, and even the English ones include log-in screens, product grids and link lists. Large English datasets all start the same cheap way: keep English pages, then drop pages that fail simple hand-written tests. The lesson asks which tests remove junk and what good text they take with it. No quantity or algorithm is taught yet.
4. QUESTIONS:
   - "In the 41 WARC files extracted when this lesson was built (files 0 to 40)": why only 41 of the pool's 200? Will the numbers hold for the whole pool?
   - "Every large English dataset starts its cleaning the same cheap way": why rules first and not a model judging quality? (Answered only later, in a closed aside of section 4.)
5. MISCONCEPTION: That "English" and "good" are the same filter, i.e. that the 45% English pages are the usable ones.
6. FOLLOW: 5

---

## 1. Language identification

1. LOST AT: Main line: "sentences whose language is known); training set every number in its table and its last layer." The sentence is broken; I have to guess it means "training set (fixed/learned) every number in its table and its last layer". The reader also has to guess what kind of thing fastText is (an unknown term) until the five steps explain it.
2. UNEXPLAINED: "fastText" (only shown through the steps); "Tatoeba", "SETimes" (glossed as "sentences whose language is known", acceptable); "hashed to its row" (OK for an engineer, but which hash, and how a collision affects the score, is not said); "a tree of small ones, which is faster" (hierarchical softmax, named only in the Sources aside); how a vector becomes a *probability* (softmax not named; inferable); the figure's "scores under each card" (only the PHP page's 0.30 is given in the text, in section 2); "k=-1" in the code aside.
3. EXPLAIN BACK: Language ID is a classifier that gives each page a probability per language; the pipeline keeps the English one as the page's English score. lid.176's loop per page: (1) replace line breaks with spaces; (2) wrap each word in "<" and ">" and cut it into all 2- to 4-character pieces (plus the whole word if it is one of 40,010 vocabulary words); (3) look up each piece's row of 16 numbers in a 2,040,010-row table (vocabulary words have their own rows, pieces are hashed into 2,000,000 shared rows); (4) average all rows into one 16-number vector for the page; (5) one linear layer turns that vector into 176 probabilities. Nothing about word order is kept; only the average is. I could not write how the table and the layer were learned (the sentence that would say it is garbled), nor how a probability is formed from the layer's output.
4. QUESTIONS:
   - "It is small and fast because it never reads word order.": how can a bag of character pieces tell close languages apart (say Spanish and Portuguese) if order is thrown away?
   - "each piece hashed to its row (so two pieces can share one)": does sharing rows make some pages score wrongly, and does it matter?
   - "One linear layer (in practice a tree of small ones, which is faster)": does the tree give the same probabilities as the one layer, or an approximation?
5. MISCONCEPTION: That the English score measures fluency or quality (the page warns against this), or that a short page gets a low score because it is bad rather than because it has few pieces.
6. FOLLOW: 4 (the steps are clear; the broken sentence and the unnamed probability step cost a pause).

Asides: the code aside is readable. The FineWeb2 aside introduces GlotLID and "noise" labels; "about 40% of the documents ... passed FineWeb's English filter" is clear.

---

## 2. Language threshold

1. LOST AT: None in the main line. Small stop: "C4 kept pages above 0.99 with another identifier, Dolma above 0.5, Nemotron-CC above 0.3": Dolma and Nemotron-CC are unknown names (fine to skim).
2. UNEXPLAINED: "Dolma", "Nemotron-CC" (names only); "Wilson's interval" (named, not explained; "95% confidence" carries it); "Qwen2.5-7B-Instruct" (fine); the chart's buttons and tick labels "0.3 0.5 0.65 0.8 0.9 0.99" (explained by the C4/Dolma/Nemotron thresholds, but 0.8 and 0.9 are not tied to anyone until the check-yourself aside).
3. EXPLAIN BACK: The language threshold is the English score a page must exceed to be kept; FineWeb keeps pages above 0.65, a value RefinedWeb chose because pages below it "usually correspond to pages without any natural text". Most pages score near 0 or near 1, so the cut takes a thin band: 78,275 pages whose top guess is English, short ones on the whole (median 605 characters against 920) but 31% of the top-guess-English tokens. A labeller model (Qwen2.5-7B-Instruct, GOOD or JUNK) called 3 of 80 random band pages GOOD, a 4% wrong-drop share (1 to 11%). The wrong drops are what the score reads badly: code and maths, and pages mixing two languages.
4. QUESTIONS:
   - "But the long ones weigh: the band holds 31% of the tokens": the 4% wrong-drop share is counted on pages; what share of the band's *tokens* is GOOD? Long good pages could be a much larger share of tokens.
   - "It is a choice: C4 kept pages above 0.99 ... Nemotron-CC above 0.3.": did anyone measure which threshold trains a better model, or are these all guesses?
   - "one model's verdicts are evidence, not truth": how often does the labeller agree with a human? (Not given.)
5. MISCONCEPTION: That the 4% is the share of good English text lost; it is a page share, and (as section 6's aside admits later) the labeller's JUNK includes "mostly another language", which pushes it down.
6. FOLLOW: 5

Asides: the check-yourself is good. The per-language threshold aside is clear.

---

## 3. Rule filter

1. LOST AT: Main line, a small stop: "(10,322 pages here; the Pipeline lab tab, the older extraction page's interactive pipeline on one WARC, reads its drops)": "the older extraction page" and "the Pipeline lab tab" are references a newcomer cannot place. Not needed to follow.
2. UNEXPLAINED: "the Pipeline lab tab", "the older extraction page"; "Advanced, A1" and "A3" (pointers only); "datatrove" (glossed as FineWeb's library, fine); the table's interval numbers (same Wilson interval as section 2, not re-said).
3. EXPLAIN BACK: A rule filter computes one statistic of a page or line, compares it with a threshold and removes the page or line when the test fails; the language threshold and the URL filter are rules too. After language ID FineWeb chains four families in order (Gopher repetition, Gopher quality, C4 line rules, FineWeb's rules), and the first failing rule removes the page; the C4 family also edits lines, and FineWeb's rules read the edited text. On 402,084 English pages each family's row counts pages it removes first: together they keep 36.7% of pages but 44.9% of tokens, because removed pages are mostly short. The labeller's wrong-drop shares range from 20% (Gopher repetition) to 59% (C4), and 24% of the kept pages are still JUNK. A rule is judged by its wrong drops and their tokens, not by how much it removes.
4. QUESTIONS:
   - "C4 line rules (pages) ... 59% (48 to 69%)": if more than half of what C4 removes is good, why keep that family at all?
   - "kept by all four ... 24% JUNK": what removes that last quarter of junk? Is the problem solved once the rules run? (Lesson 7 is hinted at only in section 8.)
   - "the first rule that fails removes the page": why this order? Would another order keep different pages?
5. MISCONCEPTION: That each row is what a family would remove alone (the check-yourself aside corrects it, but only if opened).
6. FOLLOW: 4

---

## 4. Gopher rules

1. LOST AT: Main line: "common words | how many of "the", "be", "to", "of", "and", "that", "have", "with" occur | < 2": does this count distinct words from the list present, or total occurrences? I have to guess (distinct, probably).
2. UNEXPLAINED: "(the same as the paper's unless marked)": no row is marked, so are all the same? "> 0.15 (5 words) down to 0.10 (10 words)": the 6- to 9-word thresholds are not given; "top 2-, 3-, 4-word sequence" statistic ("characters of the most frequent sequence times its count") is stated but not shown on an example; "length: words, not counting tokens made only of punctuation" against "words with a letter: its word splitter also returns punctuation marks and numbers as words": two different definitions of "word" in one table, not reconciled; "MassiveText", "MassiveWeb" (glossed); "paragraphs being blocks between blank lines" fine.
3. EXPLAIN BACK: Gopher's rules come from DeepMind's MassiveText (2021) and form two page-level families. Repetition rules compute the share of duplicate paragraphs and lines (and of the characters in them), the weight of the most frequent 2- to 4-word sequence, and the share of characters in repeated 5- to 10-word sequences, removing the page above fixed thresholds (0.30, 0.20, 0.20 to 0.16, 0.15 to 0.10). Quality rules remove pages with under 50 or over 100,000 words, mean word length outside 3 to 10, too many "#" or "...", mostly bullet lines or "..." endings, under 80% of words containing a letter, or fewer than 2 of 8 common words. Examples: a shop page with 36% duplicate lines is a right drop; a browser guide with 15.1% of characters in repeated 5-word sequences and an API guide with only 49.1% words containing a letter are wrong drops. Applied alone after language ID, repetition removes 24.6% of pages (27.0% of tokens) and quality 44.7% (32.7%).
4. QUESTIONS:
   - "Repetition is "often linked with uninformative content", in Gopher's words, but not always.": why is repetition bad for training a model in the first place: is it the content, or that the model learns to repeat?
   - "the same as the paper's unless marked": where did these exact numbers (0.30, 0.20, 0.16) come from? Were they tuned by training like FineWeb's, or picked by eye?
   - "its word splitter also returns punctuation marks and numbers as words": is that a bug in the code, or what Gopher meant? Does it explain the API guide's wrong drop?
5. MISCONCEPTION: That "word" means a whitespace-separated word everywhere; in the letter rule it includes numbers and punctuation, which is why code-heavy prose fails.
6. FOLLOW: 4

Asides: "Why many pages but few tokens" is clear (394 against 606 tokens). The "why rules" aside gives a reason the main line raises (likelihood ranking favoured repetitive text); good.

---

## 5. C4 line rules

1. LOST AT: Main line: "fewer than 3 (swapped)" in the table: "swapped" is not explained until section 7; I have to guess that the code exchanged the paper's two numbers.
2. UNEXPLAINED: "swapped" (until section 7); "NLTK", "spaCy" (an ML engineer knows them, but why the splitter matters is not said); "lorem ipsum" (placeholder text, not glossed); "bad words ... not implemented" (not implemented by whom: datatrove? so FineWeb kept obscene pages?); "the 2019-18 crawl" (inferable from CC-MAIN-2024-30); "filter_no_terminal_punct=False"; whether "too few sentences left" counts after the line deletions (implied by "left").
3. EXPLAIN BACK: C4's rules, written by Google for the T5 paper in 2019, mostly delete lines: lines with too few words, lines mentioning "javascript" and cookie or privacy notices; the page goes only when it contains "lorem ipsum" or "{" or has too few sentences left. It is the first family that edits a page, and sparrow trains on the edited text. The brace rule catches leftover scripts but also all code and LaTeX maths; here braces remove only 829 pages, while most pages C4 removes first (19,117) fail the sentence count, and 59% of C4's removals were GOOD to the labeller. C4's terminal-punctuation rule (delete lines not ending in . ? ! ") gave FineWeb its largest gain but removed about 30% of tokens, so FineWeb switched it off; on our pages alone it deletes 41% of tokens and empties 20% of pages, 18% of them GOOD. I could not write the exact order inside the family (are short lines deleted before sentences are counted?).
4. QUESTIONS:
   - "In FineWeb's tests it was the C4 rule with the largest gain, and the most expensive ... so FineWeb switched it off": why is removing tokens "expensive" if the rule helped? (The reason, token scarcity at 15T, comes only in section 8's closed aside.)
   - "Of all pages C4 removes first, the labeller called 59% GOOD": why does FineWeb keep a family that is wrong more often than right?
   - "bad words (page removed) | ... | not implemented": does FineWeb then contain the pages C4 would have removed for obscene words?
5. MISCONCEPTION: That the "javascript" rule removes pages with JavaScript code; it deletes lines mentioning the word, while the brace rule removes the page.
6. FOLLOW: 4

---

## 6. FineWeb's rules

1. LOST AT: Main line: "the second was worse, because the few pages an old crawl keeps after removing everything seen elsewhere are mostly worse ones." Deduplication has not been taught, and the reason is asserted, not explained: why would pages unique to an old crawl be worse? Second stop: "FineWeb's code cuts at 0.3, where almost no page is left": read literally, "almost no page is left" sounds like the cut removes almost everything; it must mean almost no page lies above 0.3.
2. UNEXPLAINED: "lessons 5 and 6" (repeated-page removal, only forward-referenced); "2013-48"; "more than 50 page statistics" (which?); the chart's six statistics (only line breaks per word is named; "four that FineWeb's code uses and two it does not" are not listed in the text); "a ninth training run" (the reader does not yet know there are eight runs); "flattered" (explained in brackets, fine).
3. EXPLAIN BACK: FineWeb's rules remove a page when fewer than 12% of its lines end in punctuation, more than 1% of its characters are in duplicated lines, or more than 67% of its lines are 30 characters or shorter; the code adds more than 0.3 line breaks per word. They were found by the histogram method: (1) take a better and a worse page set (FineWeb: two deduplicated versions of crawl 2013-48 whose models differed); (2) draw each candidate statistic's histogram on both; (3) put a threshold at the edge of a range where worse pages pile up and better ones are rare; (4) count what the rule removes (pages, tokens, wrong drops); (5) train with and without it at fixed compute and keep it only if the model gains. On 798 labelled pages that passed Gopher and C4 (588 GOOD, 210 JUNK), line breaks per word separates best: a cut at 0.1 removes 60 JUNK and 6 GOOD pages, while FineWeb's rules as run remove 74 JUNK and 64 GOOD. The lesson stops at step 4 for its own rule.
4. QUESTIONS:
   - "the few pages an old crawl keeps after removing everything seen elsewhere are mostly worse ones": why? Is it because good pages get recrawled and so are removed as copies?
   - "removing 60 of the 210 JUNK pages and 6 of the 588 GOOD ones ... FineWeb's rules as they ran removed 74 JUNK pages (35%) and 64 GOOD ones (11%)": is the invented rule better than FineWeb's, or is this an unfair comparison (one rule chosen on these very pages against four rules)?
   - "FineWeb's code cuts at 0.3": why did FineWeb pick 0.3 if 0.1 separates better here? Different data, or a different notion of better?
5. MISCONCEPTION: That the invented 0.1 rule beats FineWeb's family because it drops 6 GOOD pages instead of 64; the text flags "flattered" but the comparison invites the wrong conclusion.
6. FOLLOW: 3

Asides: "Why compare two versions" gives a reason for the method (better must mean "trains a better model") but not for why global dedup made it worse. "How far can this histogram be trusted" is valuable and should arguably be in the main line. The check-yourself answer is clear. The at-scale aside's "raised their average benchmark score by about 1%" is ambiguous (points or relative?).

---

## 7. Paper numbers and library defaults

1. LOST AT: Main line: "and on one WARC the older Pipeline lab found none of the 154 extra pages that 0.1 would keep in FineWeb." I have to work out that this means: those 154 pages are absent from FineWeb's published rows, so FineWeb really ran 0.01. "The older Pipeline lab" is unknown.
2. UNEXPLAINED: "the older Pipeline lab"; "a float equal to the threshold" (fine); why datatrove swapped C4's numbers (bug or choice).
3. EXPLAIN BACK: Pipelines are built from a library's example script, and datatrove's defaults differ from the papers in four places: C4's sentence and word-per-line minimums are swapped (5 and 3 instead of 3 and 5), FineWeb's duplicated-line threshold is 0.01 not the paper's 0.1, the English score must be above 0.65 rather than at least, and datatrove adds the apostrophe to the terminal marks. The C4 swap changes which of 195,749 pages survive (13,501 kept only by the paper's numbers, 1,965 only by the code's). The 0.1 in FineWeb's paper is almost certainly a typo: the average share is 0.0053 to 0.011, so 0.1 could not remove 12.47% of tokens, and pages that 0.1 would keep are missing from FineWeb. The numbers that shaped a dataset are the ones in the code that ran.
4. QUESTIONS:
   - "at least 5 sentences; at least 3 words per line (the two numbers swapped)": is the swap a bug in datatrove or a deliberate change, and does it make FineWeb better or worse? (No training run.)
   - "The numbers that shaped a dataset are the ones in the code that ran": which numbers does the course's own pipeline use? (Section 3 says it agrees with datatrove, so the code's; worth saying here.)
5. MISCONCEPTION: That FineWeb's C4 step is the published C4 filter; it is a different filter (swapped numbers, no bad words, no terminal punctuation).
6. FOLLOW: 4

---

## 8. Rule-family ablation

1. LOST AT: Main line: the recipe table, "language ID only | English above 0.65 | 345,963 | 235.4M": section 2 gave 402,084 pages and 251.6M tokens for the same cut. The reader has to infer that the difference is the duplicate removal applied "after", which is not said next to the numbers (same for 977,614 against 1,077,103).
2. UNEXPLAINED: the page and token drop against sections 2 and 3 (deduplication's effect, not stated); "Read (times)" is used in "In plain words" one paragraph before it is defined; "last evaluation of each run" (how many evaluations: only in Sources); "a two-seed spread is itself good only to a factor of about 2" (reason not given); how accuracy can be *below* chance ("SciQ falls below chance (0.204 against 0.25)"); "lesson 11", "lesson 7" (pointers); in this text extract the two-seed cells run together ("1.5711.528"), readable only with the note "Two values in a cell are two seeds".
3. EXPLAIN BACK: A rule-family ablation is lesson 2's data ablation with one family switched on at a time: six recipes from the same 41 WARCs, all with URL filter, extraction and duplicate removal, differing only in language ID and rules, each trained into sparrow for 160M tokens. The verdict for a gap is computed as: gap between the two recipes' means, divided by their pooled seed spread, but never by less than the noise floor (FineWeb's three-seed spread, 0.0114 on C4); 3 spreads or more is a real difference. All rules against language ID only: C4 bits per byte 1.391 against 1.550, a gap of -0.159, 7.0 spreads, so the rules help (with all rules read 1.46 times against 0.68); PIQA and SciQ also favour all rules, HellaSwag and ARC-Easy cannot tell. Without language ID C4 bits per byte is 2.150 and SciQ falls below chance, but since 75% of those tokens are not English and every measure is English, quality and language cannot be separated. The single-seed steps (Gopher 1.405, C4 1.403, terminal punctuation alone 1.405) give values but no verdict, and terminal punctuation's C4 score is biased because C4 itself was made with that rule.
4. QUESTIONS:
   - "Rule-family ablation: ... one family of rules switched on or off at a time": the recipes add families cumulatively (+ Gopher, + C4, + FineWeb), so is each step measuring the family alone, or the family on top of the earlier ones? Would the order change what each seems to buy?
   - "SciQ falls below chance (0.204 against 0.25)": how can a model do worse than guessing? Does that mean it learned something wrong, or is it noise?
   - "while reading their data more often (1.46 times against 0.68)": is part of the gain simply that all rules repeats its data, or does repetition only hurt? Would the verdict survive at a budget where all rules is read 10 times? (The closed aside and lesson 11 point at this.)
5. MISCONCEPTION: That the step values show Gopher's rules bring most of the gain (1.550 to 1.405); the page says one seed gives no verdict, but the table invites the reading, and the cumulative design means each step is conditional on the ones before.
6. FOLLOW: 3 (the "How sure" paragraph packs the method, the floor, four tests and four verdicts into one block of numbers; the reader follows it only with lesson 2 fresh).

Asides: "Why can a filter that removes good pages still help?" answers the question that sections 3 to 5 raise and is one of the most important ideas in the lesson; it is closed. The terminal-punctuation check-yourself gives the reason FineWeb switched it off, which section 5's main line raised. The Nemotron-CC aside is clear.

---

## Summary for later

Clear and faithful to the sections. One trap: the summary table's column "Tokens it removes first" mixes denominators (the language threshold's 31% is of top-guess-English tokens, the families' shares are of English tokens after the threshold, and terminal punctuation's 41% is alone, not first), so the rows cannot be compared or added. "C4 line rules (FineWeb's version) 1.7% (pages) + 1.1% (lines)" is clear.

---

## The end part

Three places most likely to make a newcomer give up:

1. Section 8, "How sure" and "Reading it": one dense paragraph of gaps, pooled spreads, the noise floor, a factor-of-2 caveat and four test verdicts, after a recipe table whose page counts silently differ from sections 2 and 3 (deduplication) and whose steps are cumulative though the definition says "one family switched on or off at a time".
2. Section 6, the histogram method's origin: "the second was worse, because the few pages an old crawl keeps after removing everything seen elsewhere are mostly worse ones" relies on deduplication (not yet taught) and gives no reason; then "FineWeb's code cuts at 0.3, where almost no page is left" reads as the opposite of what it means, and the 6-GOOD against 64-GOOD comparison invites a wrong conclusion.
3. Section 1, the lid.176 description: the broken sentence "training set every number in its table and its last layer", plus hashing and "a tree of small ones" in the first section of the lesson, before the reader has a reason to care.

(Runner-up: section 7's "the older Pipeline lab found none of the 154 extra pages that 0.1 would keep in FineWeb".)

Single change that would help most: in section 8, put the verdicts in a small table (pair compared, gap, spread used, spreads, verdict) instead of the "How sure" paragraph, and add one sentence before the recipe table saying that the recipes add the families one after another (each step on top of the earlier ones) and that duplicate removal is why their page counts are lower than sections 2 and 3's.
