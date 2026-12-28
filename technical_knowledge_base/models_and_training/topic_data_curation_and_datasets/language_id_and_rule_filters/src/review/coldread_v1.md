# Cold read, lesson 4 (text_v1): "Millions of pages of text: which ones should a model read?"

Reader: a PyTorch ML engineer who knows lessons 0 to 3 only through their summaries. Figure titles and step lists are read as part of the section they sit in.

---

## Opening (Where we are, The problem, the 7 core ideas, figure "Four pages after extraction")

1. LOST AT: None in the main line. The recap of lessons 2 and 3 matches the summaries. Small stumble: "the top guess of a language identifier (the language it rates most likely; section 1)" is a forward reference, but the parenthesis is enough to go on.
2. UNEXPLAINED: "41 WARC files whose extraction had finished" (why only 41 is fine, but a reader may ask whether the later numbers apply to the whole pool); "log-in screens, product grids" (clear enough).
3. EXPLAIN BACK: Extraction (lesson 3) leaves each page's main text but not necessarily good text: on 41 of the 200 WARC files, 1,077,103 pages have text, and only 45% have English as the language identifier's top guess. English pages still include log-in screens, product grids and link lists. Every large English dataset first keeps English pages, then applies cheap hand-written tests that drop any page failing one. The lesson asks which tests remove junk and what good text they remove with it, and what each group of tests buys sparrow at fixed compute. Nothing here asks for a calculation.
4. QUESTIONS:
   - "Every large English dataset starts its cleaning with the same cheap steps": why is cheapness the deciding factor? Are there expensive steps later (the course plan names a quality stage)?
   - "files 0 to 40 of the 200": will the training runs in this lesson use only these 41 files, and is 41 files enough for the 160M-token budget?
5. MISCONCEPTION: That "English" and "good" are the same filter, i.e. that the 55% non-English share is the junk being cleaned.
6. FOLLOW: 5

---

## 1. Language identification: which language is this page in?

1. LOST AT: Main line: "Look up each piece in a table of 2,000,000 rows of 16 numbers each (a piece is hashed to its row, so two rare pieces can share one)." The page never says the table's numbers and the final linear layer are learned in training on the labelled Wikipedia, Tatoeba and SETimes text; a reader can guess it, but has to. Also "A common word also keeps itself as one more piece": which words count as common (the reader cannot tell whether "crawl" gets its sixteenth piece) is not said.
2. UNEXPLAINED: "fastText" (named, then explained by the five steps, which is enough); "Tatoeba and SETimes"; "hashed"; "a common word" (the criterion); "k=-1" in the code (glossed by the comment); "the scores under each card" (the numbers themselves, except the PHP page's 0.30 given later in section 2, are only in the figure); "hierarchical softmax" (aside only); "GlotLID", "noise" labels (At scale, explained enough).
3. EXPLAIN BACK: Language ID is a classifier that gives each page a probability per language; the pipeline keeps the English one as the page's English score. lid.176 does it in five steps: (1) replace line breaks with spaces; (2) cut each word, wrapped in "<" and ">", into all its 2- to 4-character pieces (plus the word itself if common); (3) look up each piece's row of 16 numbers in a 2,000,000-row table, found by hashing, so rare pieces can collide; (4) average all those rows into one 16-number page vector; (5) one linear layer turns the vector into 176 probabilities. Nothing about word order is kept, which makes it small and fast. A score therefore measures how much the page's bag of pieces looks like each language: short pages, code and mixed-language pages score low without being bad, and fluent spam scores high. I could not write how the table and layer get their values (training is implied, not stated).
4. QUESTIONS:
   - "It is small and fast because it never reads word order." Does ignoring word order cost accuracy on anything that matters here (for example two close languages)?
   - "a fluent spam page scores high": then what removes fluent spam, if not this?
   - "about 40% of the documents extracted from Common Crawl passed FineWeb's English filter": is our 45% top-guess English (or the share above 0.65) the same quantity, and does it match?
5. MISCONCEPTION: That the English score is a confidence in quality, or that a low score means a page is not English. (The page warns against the first; the second follows naturally from the name "English score".)
6. FOLLOW: 4

---

## 2. Language threshold: how sure must the model be?

1. LOST AT: Main line: "Short text: of 23,693 pages under 100 characters whose top guess is English, 20,077 pass the threshold." This bullet sits under "The wrong drops are what the score cannot read well", but its number says 85% of very short English pages pass; the reader cannot tell whether short text is a source of wrong drops or not, and it seems to contradict "Most are short" a few lines up. Second stop: "(1 to 11% with 95% confidence)": with 3 of 80, the standard-error formula the reader knows gives a negative lower bound, so another interval method is used and not named.
2. UNEXPLAINED: "after the address block list" (table header; the URL filter is defined only in section 3); "Qwen2.5-7B-Instruct" (named as the labeller, fine); "95% confidence" interval method; "langdetect" (aside); "the older extraction page (Advanced)" (aside); "RefinedWeb", "TII", "Falcon" (glossed in one clause, enough); "Dolma", "Nemotron-CC" (bare dataset names); "The buttons under the chart" (figure). Figure axis ticks "0.3 0.5 0.65 0.8 0.9 0.99" correspond to the thresholds named in the text, which is fine.
3. EXPLAIN BACK: The language threshold is the English score a page must exceed to be kept; FineWeb keeps pages above 0.65 and removes all others, whatever the top guess. Most pages score near 0 or near 1. On the 41 WARCs, 480,359 pages have English as top guess; 402,084 pass, and 78,275 (holding 31% of those pages' tokens) are removed; the removed are often short (median 605 characters against 920). 0.65 is RefinedWeb's choice, kept by FineWeb; other datasets use 0.99, 0.5 or 0.3. A wrong drop is a removed page worth training on, judged by one local model (the labeller) reading the page; on 80 random removed pages it said GOOD for 3 (4%). The wrong drops are pages the score reads badly: code, LaTeX maths, mixed languages.
4. QUESTIONS:
   - "Lesson 1 counted the same two numbers on the whole pool in Common Crawl's own WET text: top guess English 2,417,482 pages, above 0.65 1,818,214." That is 25% removed by the threshold in WET against 16% here: is the difference the extractor (menus in other languages?) or the 41-file sample? The page gives the numbers without the comparison.
   - "the band holds 31% of the tokens of the top-guess-English pages": a third of English tokens is not a "thin band" in tokens; is the 4% wrong-drop rate per page also the rate per token (are the long removed pages the good ones)?
   - "It is one reader and a model, so its verdicts are evidence, not truth." How well does this labeller agree with a human? Has it been checked?
5. MISCONCEPTION: That the threshold mostly removes other-language pages and costs English almost nothing, because the text calls the band "thin", while it removes 31% of the English-top-guess tokens.
6. FOLLOW: 4

---

## 3. Rule filter: a statistic, a threshold, a verdict

1. LOST AT: None in the main line for the concept. Two small stops: "the Pipeline lab tab reads its drops" (what tab? the reader has not met it), and the table's token column: 27.0 + 16.8 + 1.7 + 2.1 + 8.5 removed and 44.9 kept add to 101.0%, so the reader checking the table cannot make it close.
2. UNEXPLAINED: "Pipeline lab tab"; "datatrove" (glossed as FineWeb's library, fine); "C4 line edits on pages it keeps ... 0% ... 2.1%" (meaning understandable after a moment: tokens deleted from kept pages); "(13 to 30%)" etc. (the interval method again); "Advanced, A3" (aside). The figure's "red part" and "grey part" are described, fine.
3. EXPLAIN BACK: A rule filter computes one statistic of a page or line (a count or a share), compares it with a threshold and removes the page or line if it fails. The language threshold and the URL filter (a block list of about 4.6 million domains plus banned words; 10,322 pages here) are rules of this kind. After language ID FineWeb chains four families in order: Gopher repetition, Gopher quality, C4 line rules (which edit lines and may drop the page), and FineWeb's rules (which read the edited text); the first failure removes the page. On the 402,084 English pages the chain keeps 36.7% of pages but 44.9% of tokens, and each family's wrong-drop share ranges from 20% to 59% on 80-page samples. A rule is judged by its wrong drops and the tokens it removes, not by how much it removes.
4. QUESTIONS:
   - "in this order, and the first rule that fails removes the page": why this order? Cheapest first, or the order in which they were invented?
   - "it agrees with datatrove ... on every page of WARC 0 that both read": the 3 pages not read by datatrove are explained only in the aside; fine. But why does the reader need this re-implementation at all rather than calling datatrove?
   - "kept by all four ... 24% JUNK (16 to 34%)": what removes the junk that passes all four? (Answered only as "Next: what no rule here can see" much later, and that is about duplicates, not junk.)
5. MISCONCEPTION: That each row's wrong-drop share is a property of the family alone, when it is measured on the pages the family removed first, so it depends on the order.
6. FOLLOW: 4

---

## 4. Gopher rules: does the page repeat itself, and does it look like prose?

1. LOST AT: Main line: "Other repetition rules do the same for paragraphs, for the share of characters in duplicate lines and paragraphs, for the most frequent 2-, 3- and 4-word sequence, and for all repeated 5- to 10-word sequences (each with its own limit, 0.10 to 0.30)." The statistic for "the most frequent 2-, 3- and 4-word sequence" is not defined (share of characters covered by it? by all its occurrences?), and which limit goes with which rule is not given, so the reader cannot apply the rule to a page. The password-manager example then gives one of them (15% for 5-word sequences), which helps. The quality rules' thresholds ("too few or too many words", "odd word lengths", "too many symbols, bullets or ...") are likewise not given in the main line except 80% letters and, in the aside, 50 words.
2. UNEXPLAINED: "MassiveText", "MassiveWeb" (glossed); limits per repetition rule; the upper word limit; the word-length range; symbol and bullet limits; "datatrove's word splitter" (explained by its behaviour, enough); "ranking pages by a model's likelihood" (At scale; the reader has not met perplexity filtering); "Advanced, A1".
3. EXPLAIN BACK: Gopher's rules, from DeepMind's MassiveText (2021), are two page-level families. Repetition: a duplicate line is identical to an earlier line of the page; a page with more than 30% duplicate lines is removed, and similar rules with their own limits cover paragraphs, characters in duplicates, frequent word sequences and repeated 5- to 10-word sequences. Quality: a page is removed for too few or too many words, odd word lengths, many symbols, bullets or ellipses, fewer than 80% of "words" with a letter, or fewer than 2 of 8 common words. Each family removes some good pages for format reasons: a guide that says the same steps twice, or an API guide whose "words" include numbers and punctuation. Alone after language ID, repetition removes 24.6% of English pages (27.0% of tokens), quality 44.7% (32.7%), the latter mostly short pages. I could not write each rule's statistic and threshold, so I could not compute any rule other than the duplicate-line one and the letter share.
4. QUESTIONS:
   - "Gopher's authors also say why they chose rules over a model's judgement: ranking pages by a model's likelihood favoured repetitive text." What is "a model's likelihood" ranking, and is that a problem the course comes back to?
   - "the rule counts 'words' with datatrove's word splitter, which also returns punctuation marks and numbers as words": is this a datatrove bug, or did Gopher count the same way? Is FineWeb's data shaped by it?
   - "RefinedWeb, FineWeb, Dolma and DCLM all reuse them with Gopher's thresholds": if 38% of quality drops are GOOD, why has nobody changed the thresholds?
5. MISCONCEPTION: That "repetition" means copies of the page elsewhere on the web (deduplication), rather than repetition inside one page.
6. FOLLOW: 3

---

## 5. C4 line rules: delete the junk lines, keep the rest

1. LOST AT: Main line: "a line with fewer than 3 words, a line mentioning 'javascript', and a cookie or privacy notice are deleted ... or has fewer than 5 sentences left." How a cookie or privacy notice is recognised (a keyword? which?) and how sentences are counted are not said, so the reader cannot trace the example page by hand. Also a literal HTML fragment sits in the text: "p class="lr-slogan">A line rule rescues the good lines of a page; a page rule loses them all." (a build bug, it will show on the page).
2. UNEXPLAINED: cookie/privacy detection; sentence counting; "the T5 paper" (the reader is not told that T5's paper is where C4 was made; Google is named, T5 is not); "the 2019-18 crawl" (a crawl name, fine given lesson 1); "The strongest single rule FineWeb tested" (strongest by what: model gain or tokens removed?); "filter_no_terminal_punct=False" (fine); "terminal punctuation mark (. ? ! " or ')".
3. EXPLAIN BACK: C4's rules (Google, 2019) mostly work on lines: lines under 3 words, lines mentioning javascript and cookie or privacy notices are deleted, and the page keeps the rest; the whole page is removed only for "lorem ipsum", any "{", or fewer than 5 sentences left. It is the first family that edits text, and the edited text is what sparrow trains on. The brace rule removes code and LaTeX maths (829 pages here), but most C4 removals (19,117) are pages with fewer than 5 sentences, often short real text; 59% of C4's removals were GOOD to the labeller, the highest of the four families. C4 as published also deletes lines without terminal punctuation; FineWeb switched that off because it removed about 30% of tokens; on our pages it alone deletes 41% of tokens and empties 20% of pages, 18% of those GOOD.
4. QUESTIONS:
   - "It is the strongest single rule FineWeb tested, and the most expensive": if it was the strongest (best for the model?), why switch it off? The reason (scarcity at 15T tokens) only comes in section 8's aside, so here it looks like a contradiction.
   - "most of the pages C4 removes first (19,117) fail for having fewer than 5 sentences": section 7 later says the paper's C4 needs 3 sentences, not 5. Is the "rules Google wrote" description here the paper's or datatrove's? (Here it is presented as Google's.)
   - "Headings, list items, table rows and captions rarely end in a full stop.": so with terminal punctuation on, does a page lose its headings but keep its paragraphs, and does that change what sparrow learns about structure?
5. MISCONCEPTION: That the numbers given here (3 words, 5 sentences) are C4's published rules; section 7 reveals they are datatrove's swapped values.
6. FOLLOW: 3

---

## 6. FineWeb's rules: how do you invent a rule?

1. LOST AT: Main line: "FineWeb's team had two versions of one crawl that trained models of different quality (one deduplicated per crawl, better; one deduplicated across all crawls, worse)." Deduplication is lesson 5, so the reader knows only the name (from lesson 0's stage list); and the result is surprising (removing more copies made worse data), with no reason given even in one clause. The reader has to accept it blind.
2. UNEXPLAINED: "deduplicated per crawl", "deduplicated across all crawls"; "four that FineWeb's code uses and two it does not" (the six statistics are not named in the text, only in the figure); "where almost no page is left" (beyond 0.3? clear enough); the fourth rule's status ("The code adds a fourth": is it part of "FineWeb's rules" in sections 3 and 8? apparently yes); "aggregate benchmark score by about 1%" (absolute points or relative?); "1.71B-weight models on 28B tokens"; "17 in the blog post" (aside).
3. EXPLAIN BACK: FineWeb's rules remove a page when fewer than 12% of its lines end in punctuation, more than 1% of its characters are in duplicated lines, or more than 67% of its lines are at most 30 characters; the code adds more than 0.3 line breaks per word. They were invented by a histogram method: (1) take a better and a worse set of pages; (2) draw a candidate statistic's histogram on each; (3) put the threshold at the edge of a range where worse pages pile up; (4) count what the rule removes (pages, tokens, wrong drops); (5) train with and without it at fixed compute and keep it only if the model gains. Run on 798 pages the labeller split into 588 GOOD and 210 JUNK, line breaks per word separates best: a cut at 0.1 removes 60 JUNK and 6 GOOD (flattered, chosen on the same pages); FineWeb's 0.3 removes almost nothing. FineWeb's rules together removed 35% of JUNK and 11% of GOOD here; at scale the three removed about 22% of tokens and gained about 1%.
4. QUESTIONS:
   - "one deduplicated per crawl, better; one deduplicated across all crawls, worse": why is more deduplication worse?
   - "FineWeb's code cuts at 0.3, where almost no page is left": if 0.1 separates GOOD from JUNK so well on our pages, why does FineWeb use 0.3? Was 0.3 tested by training?
   - "All of FineWeb's rules together, as they ran, removed 74 JUNK pages (35%) and 64 GOOD ones (11%)": 64 GOOD against 74 JUNK means nearly half of what the rules remove here is good; is that a good rule?
5. MISCONCEPTION: In the closed "Check yourself: where would you cut?" aside, the setup ("JUNK pages pile up at '0 to 0.1' and GOOD pages start around 0.2", and the answer's "every GOOD page between 0.12 and 0.5") does not name the statistic and reverses the direction just shown in the main line (for line breaks per word, JUNK is at the high end). A newcomer will either think the chart shows JUNK at low values or that every rule removes pages below the threshold. Main-line misconception: that the labeller's GOOD/JUNK split is the same kind of evidence as FineWeb's two crawl versions (the aside corrects it).
6. FOLLOW: 3

---

## 7. Paper numbers and library defaults: which numbers ran?

1. LOST AT: None in the main line. Small stop: "The older Pipeline lab checked it the other way on one WARC: none of the 154 extra pages that 0.1 would keep is in FineWeb." The "older Pipeline lab" is not introduced, and "is in FineWeb" (in FineWeb's released rows, the pool's FineWeb rows from lesson 1) takes a moment.
2. UNEXPLAINED: "older Pipeline lab"; "Google's c4_utils.py" (aside); "a float equal to the threshold" (clear).
3. EXPLAIN BACK: Pipelines are built from library example scripts whose defaults can differ from the papers. Three differences in datatrove: C4's sentence and word-per-line minimums are swapped (paper 3 sentences and 5 words, code 5 and 3; on 195,749 pages reaching C4 the paper's keep 187,068, the code's 175,532); FineWeb's duplicated-line-character cut is 0.1 in the paper and 0.01 in the code (9,593 removed at 0.01, 8,674 of them kept at 0.1); and the English threshold is "at least" in the paper, "above" in the code, which never mattered here. The FineWeb paper's 0.1 must be a typo: the average share is 0.0053 to 0.011, so 0.1 could not remove the 12.47% of tokens reported, and pages that 0.1 would keep are absent from FineWeb. The numbers that shaped a dataset are the code's.
4. QUESTIONS:
   - "at least 5 sentences; at least 3 words per line (the two numbers swapped)": which did C4 itself (the released dataset) use? Is the code wrong, or the paper?
   - "a cut at 0.1 could not have removed the 12.47% of tokens": an average near 0.01 does not by itself rule out a heavy tail above 0.1; is there a direct check (the 154 pages is one)?
5. MISCONCEPTION: That datatrove is buggy and FineWeb should be rebuilt with the paper's numbers, rather than that the code's numbers are the ones whose effect was measured.
6. FOLLOW: 4

---

## 8. Rule-family ablation: what does each family buy sparrow?

1. LOST AT: Main line: "Terminal punctuation alone reaches 1.405, as far as Gopher's rules, yet is worse on Wikipedia (1.601 against 1.540)". No Wikipedia numbers appear in the table or figure, and "1.540" is not said to be Gopher's recipe (or which); the reader has to guess. Earlier in the section, the pooled spread 0.0228 is twice lesson 2's C4 seed spread (0.0114) and the page does not say why it uses its own two-seed estimate instead of lesson 2's (lesson 3's summary said "never below the noise floor"); the reader who remembers lesson 2 stops to wonder which is right.
2. UNEXPLAINED: "duplicate removal (lessons 5 and 6)" and "the quality stage (lesson 7)" (named only); the Wikipedia bits per byte of each recipe; "(one seed each; the step in pooled spreads in brackets, a guide only)" (which spread is the guide built from? the two-seed one, it seems); "MMLU", "jusText", "its quality classifier" (At scale box, main line, none explained, and the reader persona does not know quality classifiers); "lesson 11"; "on the last evaluation of each run" (8 evaluations is in the aside only).
3. EXPLAIN BACK: A rule-family ablation is lesson 2's data ablation with one family switched on or off: six recipes from the same 41 WARCs, same URL filter, extraction and dedup, no quality stage, trained for 160M tokens each. Read count is 160M divided by the recipe's tokens (0.12 to 1.46 times). Without language ID C4 bits per byte is 2.150 against 1.550 with it, but 75% of that recipe's tokens are other languages and every measure is English, so the gain cannot be split into quality and language. Pooled spread is computed from the two recipes with two seeds (0.0228); a gap is gap / pooled spread: all rules against language ID only is -0.159, 7.0 spreads, real; Gopher's step is -6.4 spreads, C4's -0.1, FineWeb's -0.5 (one seed each, guide only). On the tests, PIQA and SciQ favour all rules (4.5 and 3.2 spreads), HellaSwag and ARC-Easy cannot tell. Removing pages at fixed tokens does not shorten training, so a filter with wrong drops can still help while data is plentiful; at 15T tokens the lost text means more repetition.
4. QUESTIONS:
   - "C4's reference text passed that very rule, so text cut by it looks like C4": then does the C4 measure flatter C4's line rules too, and FineWeb's punctuation rule (12% of lines ending in punctuation)? How much of Gopher's gain is the same bias?
   - "Their pooled seed spread on C4 is 0.0228": why not lesson 2's 0.0114 (measured on FineWeb rows with more seeds)? Would the verdicts change?
   - "At 15T tokens the English web is not large enough to avoid repetition" (aside): how large is it? The lesson gives 2.5 billion pages per crawl but no English token count for the web.
5. MISCONCEPTION: That C4's and FineWeb's rules do nothing (the one-seed steps -0.1 and -0.5 are "no verdict", not "no effect"); and that the rules' 7.0-spread gain is all quality, when part may be likeness to C4's reference text.
6. FOLLOW: 3

---

## Summary for later

1. LOST AT: "FineWeb's rules | 41.7% | 43% GOOD" and "C4 line rules (FineWeb's version) | 13.0%". These "alone" token shares appear here for the first time (the body gave only first-failure shares, 8.5% and 1.7% + 2.1%), and 41.7% alone clashes with the 22% FineWeb reports for its three rules at scale, with no comment. The table also puts "alone" token shares beside wrong-drop shares measured on first-failure samples, two different populations in one row.
2. UNEXPLAINED: "stop words" (in New terms; never used in the body); the 13.0% and 41.7% figures.
3. EXPLAIN BACK: Recaps the seven ideas consistently with the body; the "still open" part says no rule sees that a page copies another, and exact copies are still 4.2% of the remaining English pages.
4. QUESTIONS:
   - "FineWeb's rules ... 41.7%": why does it remove almost twice the share FineWeb's paper reports (22%)? Is it the fourth rule, the extractor, or the crawl?
   - "exact copies still make up 4.2%": is 4.2% a lot? What fraction of tokens?
5. MISCONCEPTION: That the summary table's wrong-drop column is the cost of each family applied alone.
6. FOLLOW: 4

---

## The three places most likely to make a newcomer give up

1. Section 8, "Reading it" and "How sure": a dense paragraph of numbers, with Wikipedia scores that appear nowhere in the table, a pooled spread that silently differs from lesson 2's, and one-seed "guide" spreads beside two-seed verdicts; plus an At scale box built on MMLU, jusText and a quality classifier, all unknown.
2. Section 4's repetition rules: the statistics for "the most frequent 2-, 3- and 4-word sequence" and the repeated 5- to 10-word sequences, with "each with its own limit, 0.10 to 0.30", are named but not defined or matched to thresholds, so the reader cannot apply them (and the quality family's thresholds are similarly partly missing).
3. Section 6's starting point: "one deduplicated per crawl, better; one deduplicated across all crawls, worse" asks a reader who has not met deduplication to accept a counterintuitive result as the foundation of the method; and the "where would you cut?" aside reverses the direction of the chart just shown.

Also to fix: the leaked HTML fragment "p class="lr-slogan">" in section 5; the "Short text" bullet in section 2 whose number contradicts its heading; the section 3 table's token column summing to 101%; section 5 presenting datatrove's C4 numbers (3 words, 5 sentences) as Google's before section 7 says they are swapped; the "section 8 gives both" in section 3's answer (section 8 gives training results, not alone-counts).

## The single change that would help most

Give every rule its statistic and threshold in one place in the main line (a compact table per family: rule, how the statistic is computed, threshold, direction), including the C4 sentence count and cookie detection, marking where the code differs from the paper; and in section 8 put each recipe's Wikipedia score in the table and say in one sentence which spread the verdicts use and why it is not lesson 2's.
