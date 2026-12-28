# Cold read, lesson 4 (text v3): "Millions of pages of text: which ones should a model read?"

Reader: ML engineer, knows only lessons 0 to 3's summaries on this subject.

## Opening (Where we are, The problem, core ideas, opening figure)

1. LOST AT: None. Main line. Everything it leans on (sparrow, recipe, bits per byte on C4, seed spreads, "cannot tell", the pool, trafilatura, FineWeb) is either in the earlier summaries or glossed in a clause right there.
2. UNEXPLAINED: "language identifier" (the text points ahead to section 1, which is fine); "log-in screens, product grids" are plain words. "41 WARC files extracted when this lesson was built (files 0 to 40)": why 41 and not the pool's 200 is not said.
3. EXPLAIN BACK: Extraction gives main text, but much of it is not worth training on. In WARCs 0 to 40, 1,077,103 pages have text, and only 45% are guessed English; even the English ones include log-in screens, product grids and link lists. Every large English dataset first keeps English pages, then drops pages that fail simple hand-written tests. The lesson asks which tests remove junk and what good text they take with it. Nothing missing.
4. QUESTIONS:
   - "In the 41 WARC files extracted when this lesson was built (files 0 to 40)": why only 41 of the 200, and will the numbers here match the whole pool?
   - "Every large English dataset starts its cleaning the same cheap way": why rules first rather than a learned quality model, which sounds more natural to an ML engineer? (Answered later, but only in a section 4 aside.)
5. MISCONCEPTION: that "English" and "good" go together: once a page is English, it is fine.
6. FOLLOW: 5

## 1 Language identification

1. LOST AT: None that stops the main line. The closest is "Look up each piece's row of 16 numbers in a table of 2,040,010 rows (how a piece finds its row: the box below the list)." The main line never says how a piece maps to a row or where 2,040,010 comes from (40,010 words + 2,000,000 hash rows is only in the aside). An ML engineer reads it as "an embedding table" and goes on. Minor, main line, answered in an aside.
2. UNEXPLAINED: "fastText" (the five steps make up for it); "Tatoeba and SETimes" (names only, harmless); "its table" in "Every number in its table and in its last layer was learned" is used before step 3 introduces the table; how a page is cut into "words" (spaces? punctuation?) is not said; "page 8579" in the figure caption (doc id from lesson 1, fine); "hierarchical softmax" (aside, explained there).
3. EXPLAIN BACK: Language ID gives a probability per language, and the pipeline keeps the English one, the page's English score. lid.176 works as follows. (1) Replace line breaks with spaces. (2) Cut each word, wrapped in "<" and ">", into all its 2- to 4-character pieces, plus the word itself if it is one of 40,010 vocabulary words. (3) Look up each piece's 16-number row in a learned table. (4) Average all rows into one 16-number page vector; word order is thrown away. (5) Apply a linear layer to get 176 scores, then softmax them to probabilities. The score measures how much the bag of pieces looks like a language, not page quality. I could not write from the main line how a piece finds its row, or whether long pages are truncated.
4. QUESTIONS:
   - "Average all the rows of all the page's pieces": if a page is half English and half German, does the average land in between, so that both probabilities are about 0.5? (The cookie notice hints yes, but no number is given in the text.)
   - "It is small and fast because it never reads word order": does throwing away word order ever cost accuracy, for example on close languages that share spellings?
   - "trained on Wikipedia, Tatoeba and SETimes text": does a model trained on clean sentences score web junk (menus, code) sensibly? The section says code "looks like no language", but where does that probability mass go?
5. MISCONCEPTION: The page names this one itself: that the English score measures quality. A second likely one: that the 16-number rows are hand-set character statistics rather than learned weights.
6. FOLLOW: 4

## 2 Language threshold

1. LOST AT: None in the main line. Small snags: the table header "after the address block list and extraction" uses "address block list" before the URL filter is described (section 3). Also, "(1 to 11% with 95% confidence, Wilson's interval)" names Wilson's interval without saying what it is; the reader can take it as "a confidence interval for a proportion".
2. UNEXPLAINED: "address block list"; "Wilson's interval"; "TII", "Falcon" (names, harmless); "another identifier" for C4 (the aside names langdetect); whether Dolma's 0.5 and Nemotron-CC's 0.3 are on the same identifier as lid.176 is not said; "Qwen2.5-7B-Instruct" (named; fine).
3. EXPLAIN BACK: A page is kept only when its English score is above 0.65; every other page is removed, whatever its top guess. Most pages score near 0 or near 1. Of 480,359 top-guess-English pages, 402,084 pass. The 78,275 removed ones are shorter (median 605 characters against 920) but hold 31% of the top-guess-English tokens. 0.65 is RefinedWeb's choice, which FineWeb kept; other datasets used 0.99, 0.5 and 0.3. A local model labels pages GOOD or JUNK. Of 80 removed-band pages it called 3 GOOD, one of them its own error, which leaves 2 real wrong drops (about 3%), both pages mixing two languages. Code also lowers the score.
4. QUESTIONS:
   - "C4 kept pages above 0.99 with another identifier; Dolma (AI2's open dataset) above 0.5; Nemotron-CC (NVIDIA's) above 0.3": are these numbers comparable at all if the identifiers differ? Is 0.3 on one model "looser" than 0.65 on another?
   - "the band holds 31% of the tokens of the top-guess-English pages" while only 2 of 80 sampled pages are real wrong drops: is the sample by pages hiding where the tokens are? A long bilingual page weighs much more than a short notice.
   - "one model's verdicts are evidence, not truth": how often does the labeller err in general? One error in 3 GOOD is a large share.
5. MISCONCEPTION: that removing 31% of the English-guessed tokens is mostly a loss of good English text. The sample says these pages are mostly not prose, but the large token share invites the opposite reading.
6. FOLLOW: 4

## 3 Rule filter

1. LOST AT: None stops the main line, but the parenthesis "(10,322 pages here; the Pipeline lab tab, an interactive pipeline on one WARC kept from the old version of lesson 3's page, reads its drops)" is site bookkeeping inside a definition paragraph. A newcomer stalls on "the old version of lesson 3's page", which they have never seen. Main line.
2. UNEXPLAINED: "Gopher" and "C4 line rules" are used as family names before section 4 and 5 explain them (the one-line questions are enough for now); "code braces"; "datatrove" (glossed); in the table, the row "C4 line edits on the pages all four keep: 0% / 1.1% / not read" takes effort to read; "seed 0" in the aside.
3. EXPLAIN BACK: A rule filter computes one statistic of a page or line, compares it with a threshold, and removes the page (or line) when the test fails; the language threshold and the URL filter are rules too. After language ID, FineWeb runs four families in order: Gopher repetition, Gopher quality, C4 line rules, FineWeb's rules. The first failure removes the page. The table counts each page under the family that removed it first. In order, the families remove about 25%, 27%, 5% and 7% of English pages, and all four together keep 37% of the pages but 45% of the tokens, because the removed pages are short. A wrong drop rate comes from 80 labelled removed pages per family: 20% GOOD for Gopher repetition, rising to 59% for C4. Nothing missing.
4. QUESTIONS:
   - "C4 line rules (pages) ... 59% (48 to 69%)": if most of what a family removes is GOOD, why keep the family at all? (Section 8 answers part, but the question is raised here.)
   - "it agrees with datatrove, FineWeb's own library, on every page of WARC 0 that both read": does "agree" mean the same verdict or the same edited text?
   - "Wrong drops (labeller called GOOD)": the labeller's GOOD includes short real text, while the rules are built to remove short text. Are the labeller and the rules measuring the same thing?
5. MISCONCEPTION: that the shares in the table are what each family removes on its own. The check-yourself aside corrects it, but only for readers who open it.
6. FOLLOW: 4

## 4 Gopher rules

1. LOST AT: "repeated 5- to 10-word sequences | share of characters in sequences that repeat one seen earlier in the page | > 0.15 (5 words) down to 0.10 (10 words)". Main line, rule table. The thresholds for 6 to 9 words are not given, and the text does not say whether each length is checked separately or whether the first occurrence counts. The reader cannot compute the rule. Also "A word here is whatever datatrove's word splitter returns": the reader has to guess how it splits.
2. UNEXPLAINED: "datatrove's word splitter" (its behaviour); the 6- to 9-word thresholds; what counts as "a bullet"; "n-grams" (summary wording; the section says "word sequences", and "n-gram" was used in section 1 for characters); "a model's likelihood" in the aside (understandable to an ML engineer).
3. EXPLAIN BACK: Gopher's rules, from DeepMind's MassiveText (2021), come in two families. Repetition rules remove a page whose duplicate paragraphs or lines pass 30% (or 20% of characters), whose most frequent 2- to 4-word sequence covers too many characters, or whose repeated 5- to 10-word sequences cover 15% down to 10% of characters. Quality rules remove a page with fewer than 50 or more than 100,000 words, a mean word length outside 3 to 10, too many "#" or "...", mostly bullet lines, under 80% of words containing a letter, or fewer than 2 of eight common words. A shop page with 36% duplicate lines is a right drop. A password guide that repeats its steps (15.1% over 15%) and an API guide full of code (49.1% words with letters) are wrong drops. The quality family removes many pages but few tokens because its pages are short. I could not write the 5- to 10-word rule exactly.
4. QUESTIONS:
   - "thresholds the same in the paper and the code": where do 0.30, 0.20, 0.18, 0.16 and the eight common words come from? Were they tested by training, or hand-picked? (Section 6 later says how FineWeb invented its rules, but nothing says how Gopher did.)
   - "since numbers and punctuation marks count as words in this rule, a page of prose full of them can fail too": why not count only real words? Is this a known flaw that later datasets fixed?
   - "Gopher's authors also say why they chose rules over a model's judgement: ranking pages by a model's likelihood favoured repetitive text" (aside): does that still hold for the quality classifiers of lesson 7?
5. MISCONCEPTION: that repetition rules catch copied pages across the web. They look only within one page; the closing of the lesson says this, but only at the very end.
6. FOLLOW: 4

## 5 C4 line rules

1. LOST AT: "Braces remove only 829 pages here, though; most pages C4 removes first (19,117) have fewer than 5 sentences". Main line. It reads as if 19,117 were all the pages C4 removes first, but 5.0% of 402,084 is about 20,100. So 19,117 is presumably the too-few-sentences count, and the reader has to work that out. Also, in the rule table the datatrove column is blank for "javascript", cookie and "lorem ipsum": does blank mean "same as Google"?
2. UNEXPLAINED: "NLTK's sentence splitter", "spaCy's splitter" (tool names; that splitters differ is the point, fine); "2019-18 crawl" (inferable from lesson 1's CC-MAIN naming); "the C4 rule with the largest gain" (gain on what measure?); "filter_no_terminal_punct=False" (code, fine); blank cells in the datatrove column.
3. EXPLAIN BACK: C4's rules (Google, 2019) mostly delete lines: lines with fewer than 5 words (3 in datatrove), lines mentioning "javascript", and cookie or policy notices. The rest of the page stays. A page is removed if it contains "lorem ipsum" or "{", or if fewer than 3 sentences are left (5 in datatrove). The brace rule removes every page with code or LaTeX. Most C4 page removals are short pages, and the labeller called 59% of them GOOD. C4's terminal-punctuation rule deletes lines that do not end in . ? ! or "; FineWeb found it the best but the most expensive C4 rule (about 30% of tokens) and switched it off. On our pages it alone deletes 41% of tokens and empties 20% of pages.
4. QUESTIONS:
   - "here one costs a third of the text": the section's own number is 41%, and "about 30%" is FineWeb's 2019-18 figure. Which is it, and why do they differ?
   - "In FineWeb's tests it was the C4 rule with the largest gain, and the most expensive": if it gave the largest gain, why is cost a reason to switch it off? (The answer, scarcity at 15T tokens, comes in a section 8 aside, not here.)
   - "One '{' removes the whole page": why did FineWeb keep a rule that deletes all code and maths, when it knew this?
5. MISCONCEPTION: that "C4" here is the same as the C4 reference set used for bits per byte, so that filtering with C4's rules is neutral. Section 8 shows it is not, but readers will not connect the two here.
6. FOLLOW: 4

## 6 FineWeb's rules

1. LOST AT: "Both had repeated pages removed (how, lessons 5 and 6 teach): one within that crawl only, the other also against every later crawl. The second kept only the pages no later crawl had again, about 10%, and FineWeb found them worse than the ones removed". Main line. The reader cannot tell which two sets of pages were histogrammed. Are they the two versions, or the 10% kept against the 90% removed? Which one is "better"? Removing copies across crawls is not yet taught, and the surprising result (deduplication made the data worse) rests on one short clause. A newcomer has to reread this two or three times and may still guess.
2. UNEXPLAINED: "end in punctuation" in the definition (which marks? the same as C4's terminal punctuation?); "2013-48"; "deduplicated ... against every later crawl"; "more than 50 page statistics"; "16 candidate rules"; the six statistics behind the buttons (not named in the text); "line breaks per word" as the statistic of "FineWeb's fourth rule" when the definition called that rule something "the code adds".
3. EXPLAIN BACK: FineWeb's rules remove a page when fewer than 12% of its lines end in punctuation, when more than 1% of its characters are in duplicated lines, or when more than 67% of its lines are 30 characters or shorter. The code adds a fourth rule: more than 0.3 line breaks per word. The method: (1) take a better and a worse set of pages; (2) histogram one statistic on each; (3) put the threshold at the edge of a range where worse pages pile up and better ones are rare; (4) count what it removes; (5) keep it only if training gains. On our pool, 798 labelled pages (588 GOOD, 210 JUNK) separate best on line breaks per word: a cut at 0.1 removes 60 JUNK and 6 GOOD (flattered, since the cut was chosen on the same pages). FineWeb's rules as run remove 35% of JUNK and 11% of GOOD. I could not write which two sets FineWeb used as "better" and "worse".
4. QUESTIONS:
   - "FineWeb found them worse than the ones removed: pages worth reading tend to be crawled again and copied": does this mean deduplication is harmful? That is a startling claim to meet before the deduplication lessons.
   - "FineWeb's code cuts at 0.3, where almost no page lies above it": then what does the fourth rule do? Why did FineWeb choose a cut that barely bites?
   - "fewer than 12% of its lines end in punctuation": is this the C4 terminal-punctuation rule turned into a cheap page ratio? Section 5 says FineWeb "looked for cheaper rules (section 6)" but never makes the link explicit.
5. MISCONCEPTION: that the "better" set was hand-picked good sites. The aside corrects it, but the main line leaves room for it. A second: that FineWeb's histograms used a labeller like ours.
6. FOLLOW: 3

## 7 Paper numbers and library defaults

1. LOST AT: "0.1 could hardly remove the paper's 12.47% of tokens". Main line. The 12.47% appears only in the closed "At scale" aside of section 6, and nothing in the main line says which rule it belongs to. Just before it, "FineWeb's blog post gives the mean share of characters in duplicated lines as 0.0053 to 0.011": the reader cannot tell what this is a mean over (datasets? crawls?) or why a mean near 0.01 points to a 0.01 threshold. The typo argument comes in three compressed clauses.
2. UNEXPLAINED: "12.47%"; "mean share ... 0.0053 to 0.011" (mean of what); "the 154 extra pages 0.1 would keep (one WARC)" and "the Pipeline lab tab" (where it was found); why the code's numbers keep 1,965 pages that the paper's numbers remove.
3. EXPLAIN BACK: Pipelines run a library's defaults, which can differ from the papers. In datatrove, C4's two numbers are swapped: at least 5 sentences and 3 words per line instead of 3 and 5. The paper's numbers keep about 11,500 more pages here. FineWeb's duplicated-line rule runs at 0.01, not the paper's 0.1, and 0.1 would keep 8,674 of the 9,593 pages it removes. Language: the code keeps scores above 0.65 rather than at least 0.65, which changes nothing here. Datatrove adds the apostrophe to C4's end marks. The paper's 0.1 is almost surely a typo, because 0.1 removes too little and FineWeb's published rows lack pages that 0.1 would have kept. Lesson: what ran is the code.
4. QUESTIONS:
   - "13,501 kept only by the paper's, 1,965 only by the code's": how can the stricter sentence count keep pages the paper's numbers remove? (Presumably because 3-word lines survive and add sentences, but this is not said.)
   - "The paper's 0.1 is almost certainly a typo": did FineWeb's authors ever confirm it? If not, how sure is "almost certainly"?
   - "Pipelines are built from a library's example script": do other datasets (Dolma, DCLM) have similar mismatches, and how would I check a dataset I use?
5. MISCONCEPTION: that the swapped C4 numbers are a bug that hurt FineWeb. The section shows only that they differ, not which is better.
6. FOLLOW: 3

## 8 Rule-family ablation

1. LOST AT: None stops the main line; the yardstick is from lesson 2. Two snags. First, "The tests: at the C4 step HellaSwag falls from 0.277 to 0.267 while C4 bits per byte hardly moves (one seed, no verdict). Only SciQ is far above chance at this size." The reader cannot tell what point is being made. Second, the results table packs two seeds into one cell with no separator (as extracted: "1.5711.528"), which is unreadable in this text form.
2. UNEXPLAINED: "MinHash" (pointer to lessons 5 and 6, acceptable); "the course's noise floor (FineWeb's three-seed spread for that measure)" (the noise floor is known from lesson 3; "three-seed" is new but clear); "8 evaluations" (aside); "MMLU" (glossed in the aside); "jusText" (glossed); "quality classifier" (glossed with a pointer to lesson 7).
3. EXPLAIN BACK: The ablation switches families on one after another, each on top of the earlier ones, with the same pipeline, model and 160M tokens. It builds six recipes from 41 WARCs, deduplicated after the rules: none, language ID, plus Gopher, plus C4, plus FineWeb's rules, and language ID with terminal punctuation alone. How it is scored: a verdict divides the gap between two recipes' means by their pooled two-seed spread (never less than FineWeb's three-seed spread) and calls 3 or more real. All rules against language ID alone: C4 bits per byte 1.391 against 1.550 (7.0 spreads, better), PIQA and SciQ better, HellaSwag and ARC-Easy cannot tell, even though the all-rules recipe is read 1.46 times against 0.68. Without language ID, C4 bits per byte is 2.150. The language gain cannot be separated from quality, since every measure is English. Single seeds for the intermediate steps give values only, so which family brings the gain is open. Terminal punctuation alone matches Gopher on C4, but C4's own text was cut by that rule.
4. QUESTIONS:
   - "SciQ falls below chance (0.204 against 0.25)": how can a model score below chance? Is that noise, or does it pick wrong endings systematically?
   - "Single runs suggest most of the gain comes with Gopher's rules, but one seed per step gives no verdict": why not run a second seed on the Gopher and C4 steps, when it settles the main open question of the lesson?
   - "while reading their data more often (1.46 times against 0.68)": language ID only never even sees all its data, while all rules repeats its data. Does that comparison favour or penalise all rules, and by how much? (The aside points to lesson 11.)
5. MISCONCEPTION: that since each step is "on top of the earlier ones", the per-step differences are what each family is worth on its own. The text says otherwise, but the table invites it. A second: that wrong drops do not matter at all. The aside limits this to fixed compute with plenty of data.
6. FOLLOW: 4

## Summary for later

1. LOST AT: None.
2. UNEXPLAINED: "n-grams" in the Gopher line (the section said "word sequences"; "n-gram" was introduced for characters in section 1).
3. EXPLAIN BACK: It restates the seven ideas with their key numbers, and gives a table of each family's first-removal token share and wrong-drop rate. The language threshold and terminal punctuation are stated outside the chain. The open question: rules read one page at a time, so copies across pages (4.2% exact copies left) need deduplication, in lesson 5.
4. QUESTIONS:
   - "terminal punctuation, off in FineWeb, would delete a third of the text" next to "remove 41% of their tokens" in the same summary: which figure should the reader remember?
   - "C4 line rules (FineWeb's version) 1.7% (pages) + 1.1% (lines) 59% GOOD": the 59% applies to the pages only. Is it clear the lines were not labelled?
5. MISCONCEPTION: that "a third" and "41%" are the same measurement.
6. FOLLOW: 4

## End

The three places most likely to make a newcomer give up:
1. Section 6, the paragraph on FineWeb's two versions of the 2013-48 crawl. It is unclear which pages are "better" and which are "worse". It rests on cross-crawl deduplication, which is not yet taught. And the surprising result (deduplication made data worse) gets one clause of reason.
2. Section 7, the argument that 0.1 is a typo. It relies on "12.47%", which appears only in a closed aside of section 6, and on a "mean share ... 0.0053 to 0.011" whose population is not stated.
3. Section 8's two tables in a row. The six-recipe result table has two-seed cells and eight columns, and the verdict table follows. Then the "Reading it" paragraph has a HellaSwag remark whose point is unclear. That is a lot of numbers before the one-sentence takeaway.

The single change that would help most: rewrite section 6's histogram-method paragraph to say plainly what was compared. For example: "Version A removed copies within 2013-48 only; version B also removed every page found again in a later crawl, keeping about 10%. Models trained on B's kept pages did worse than on the pages B removed, so FineWeb used B's removed pages as 'better' and its kept pages as 'worse'" (or whatever the true pairing is). Add one sentence of why "crawled again" signals worth. Then name the three rules' token costs (including the 12.47% of the duplicated-line rule) in the main line, so section 7 can lean on them.
