# Runs of lesson 14 (Retrieval as a tool): the plan

Written on 2026-12-24, before any run. Later changes are dated at the end.

**Question.** One search, or a model that decides itself when to search, what for, and when it has enough?

## Data
- HotpotQA, development set (7,405 questions, two marked paragraphs each). Not used: every question of lesson 15 (its train, dev, test and final files), the world's 1,000 questions (lesson 12 splits them), and every question that shares a marked paragraph with one of lesson 15's. From the rest, seed 14: **200 bridge and 200 comparison questions** (counted), 40 and 40 more for **practice** (prompts are chosen on these only).
  In HotpotQA four of five are bridge questions; we draw the same number of each to be able to look at each kind. A total over the 400 is therefore not HotpotQA's.
- Library: every paragraph that belongs to any of the 7,405 questions. An easy library: both marked paragraphs of each question are in it, and only first paragraphs of articles.
- SciFact: the 300 test claims (188 with a verdict) and 5,183 abstracts.
- Search: wren's own from lesson 7, BM25 and MiniLM joined by RRF (k = 60), first 3.

## Readers
Qwen2.5-7B-Instruct (wren), greedy, vLLM 0.35. Second reader, newer: Qwen3.5-4B, thinking off. A frontier model (`claude -p`) on 40 of the questions, below.

## Arms on the 400
- `memory`: no passage. `one3`: one search with the question, 3 passages.
- `loop`: the printed loop (loop.py), at most 5 searches, 3 passages each.
- `same`: **one search with the question, and as many passages as the loop read for that same question** (3 x its number of searches, at least 3). `one6`, `one15`: 6 and 15 for everybody.
- `loop1`, `loop2`, `loop3`: the loop with a limit of 1, 2, 3.
Prompts: three wordings of the loop's instructions (A plain; B says that a result may name what has to be searched next; C is B and asks for a sentence before each search), and two of the one-search prompt (plain; "first say what the passages tell you"). Each side takes the wording with the most right answers on the 80 practice questions; a tie goes to the shorter.

## What is counted
- **Right**: after HotpotQA's normalising (lower case, no punctuation, no a/an/the) the answers are equal, or all words of one are in the other and the longer has at most twice as many words plus one; yes and no must be equal. Checked by hand on the practice answers before the count. HotpotQA's exact match and F1 are kept beside it.
- **Both found**: both marked paragraphs are among the passages the model was given.
- Searches for each question, tokens read (summed over all calls), tokens written, seconds.

## Comparisons (paired over questions, 95% range, 10,000 redraws; bridge and comparison apart)
1. **Main: loop minus `same`, right answers, bridge questions.** "A better second query, not only more passages" needs a range above 0.
2. Loop minus `one3`, bridge; the same two for comparison questions; the same with both found.
3. All others are second looks and are called so.

## What goes wrong, counted on the loop's runs (automatic rules)
- Never searched. Stopped too early: answered by itself before the limit, a marked paragraph still missing. Asked twice: a query equal to an earlier one after normalising, or one that brought the same 3 passages. Ran on: another search after both were found. Reached the limit.
- Where a wrong answer was lost: never searched; searched, and at least one paragraph never came; both came, and the answer is wrong.
- The second query of a bridge question: does it hold a word that is not in the question and is in the first result?

## Claims
The loop (limit 5) against one search (3 abstracts), the same instructions otherwise, on the 300: right of the 188 and right "Unable" on the 112, searches for each claim. Expectation: one search is usually enough.

## The bill
40 of the questions (20 and 20, the first of each kind), one at a time, nothing else on the card: loop and one search; tokens read, tokens read without the part that a prefix cache can reuse, seconds, with and without the cache; three repeats, the median.

## Frontier model
`claude -p`, at most 150 calls in all, neutral wording, no tools of its own, each step a call: it gets the transcript of up to 10 separate questions and answers for each with a query or an answer. 40 bridge questions (the first 40 of the 200): loop with a limit of 5, `same` for its own number of searches, and memory (these questions are public and old: it may know the answers). Main number: both found.

## grep against an index, on a code repository
- vLLM 0.35.0's own Python files without `third_party` (Apache-2.0), because it is newer than the 7B model.
- 64 functions or classes, seed 14, one for each file, with a docstring of at least 60 characters and a name that is defined exactly once. Two questions for each, fixed before any search: **by name** ("Which file defines `x`?") and **in other words** (written by a frontier model from the source: what a developer would ask who knows no name in the code; checked by a script: neither the name nor a file name in it).
- Tools: `grep` (a regular expression; the first 20 matching lines with their paths, and how many there are) against `search` (pieces of at most 40 lines cut at `def` and `class`, BM25 and MiniLM joined, first 5). The same loop, limit 5, the same model; answer: one path. A third arm has both tools.
- Counted: right file, tokens read, searches. One search with the question itself, right file in the first 5: BM25, MiniLM, joined, and Qwen3-Embedding-0.6B, the stronger embedding model of lesson 3.
- The frontier model on the 64 questions in other words, grep against search, if the 150 calls allow.
- Fresh files: seconds to build the index.

## 24 December 2026, after the practice questions, before any counted question
Practice (80 questions, right): loop A 43, B 43, C 38; one search P 40, Q 45; memory 27. Chosen: loop A (a tie with B, the shorter), one search Q. I read every answer that is not an exact match: the rule for "right" stays as it is. It is strict on a few ("Ranulph Fiennes" against "Sir Ranulph Twisleton-Wykeham-Fiennes", "Lev Yilmaz" against "Levni Yilmaz") and it is the same for every arm.
Seen on practice and to be counted: A searches 1.24 times a question on average, so the model often stops after one search.

## Second change, 24 December 2026, after the first counted runs of the 7B (loop, same, memory, one3, one6) had been read
Read so far: the loop with wording A searches 1.19 times a question and is not ahead of `same` (195 and 197 right of 400). On practice the wordings B and C searched more (1.45 and 1.93 times) and found both paragraphs more often (34 and 51 of 80, A 31), but had no more right answers. So as a **second look, not the main comparison**: wordings B and C on the 400, each against one search with its own number of passages (`same:B`, `same:C`). To be reported whatever comes out.
Also: on practice, C failed 9 times and B twice only in the form of the last line ("-answer: X"). Beside the strict count, a second count reads such a line as X, the same way for every arm (`loose` in run.py).
Claims: with one search the model answers with the bare word, without the tag, 300 times of 300; the loop leaves the tag out 47 times. So for the claims, in both arms, a missing tag means: the last of the three words in the last line of the answer.

## Third change, 24 December 2026, after wordings B and C had been read
The lesson prints the loop with wording C (loop.py's RULES), because its runs show the idea more clearly; the planned main comparison stays the one with wording A and is reported first. "Right" on the page is the second count (a slip in the form of the last line is read), the same for every arm; the strict count stands beside it.
Added runs, planned now and not read yet: the claims with the two extra sentences (`claims loop:C`), and the bill of the loop with wording C and of one search with 15 passages, three repeats each.

## What was done of this, 24 December 2026, at the end
The second reader (Qwen3.5-4B, planned) chose the plain wording and search prompt Q on the 80 practice questions; its count, claims and code runs are done. It ran without thinking; on the code questions it often ended without an answer (with the index 85 of 128), so the page gives that in a closed box only.
Not run at that time, because both cards were wanted by others (run later, see the fourth change): the claims with the two extra sentences, and the bill in seconds of wording C and of one search with 15 passages. The page says that its seconds are those of the plain wording; tokens for wording C come from the counted runs.

## Fourth change, 24 December 2026, after the first review round, before these runs
One short hold: `demo.py` once as printed (loop.py got comments and line breaks only, its syntax tree is unchanged; the output is cut at 110 characters instead of 90), saved as out/demo_live.txt; the bill of the loop with wording C, three repeats, the same 40 questions one at a time. If time is left: the claims with the two extra sentences (planned in the third change; to be reported whatever comes out), one search with 15 passages.

Result of that hold (card 1, card 0 busy): all four parts ran. demo.py ran as printed; wren worded its two queries a little differently from the saved run and gave the same answer. The claims with the two extra sentences: right of the 188 131 (one search 148, surely fewer), right of the 112 85 (82, cannot tell). The page now says that the harm on the 112 belongs to the plain wording and that the other wording harms the 188.

## 24 December 2026, after the second review round: a count over saved runs, no new run
The newer model's loop against its one search with 15 passages, split by who had both paragraphs, and the claims over all 300 (l14_results.py). Both were looked at after the results were known; the page calls the first a second look.

## 24 December 2026, after the third review round: one count of "right", no new run
From now on the page uses the strict count (only what stands inside the tags) in every table, figure and sentence about the HotpotQA questions; this replaces the choice made above to show the second count. Both results were known when this was decided. The second count (`loose`) is in one closed box of section 4 with the three rows that it changes. It changes one verdict: wren told to plan against equal reading, bridge, 80 : 77, cannot tell, instead of 103 : 77, surely more.
The exception is the claims: one search never wrote the tags (300 of 300), so there the last of the three words in the last line still counts, on both sides, as fixed above; the page says so.
Also counted over the saved runs, after the results were known: for the 180 runs in which wren (plain rules) searched once, how often its own query and how often the question itself brought both paragraphs. Ranges in which questions that share a marked paragraph are drawn together were tried once: no verdict changes.

## 24 December 2026, after the fourth review round: counts over saved runs, no new run
All ranges on the HotpotQA questions now draw questions that share a marked paragraph together (l14_results.py); no verdict changes. Added after the results were known: the newer model's loop minus one search with 15 passages on the 39 questions where only the latter had both paragraphs; how often Claude Opus's grep patterns hold the exact name (first pattern 3 of 64, any 6). The second count corrects the page, which had told of one question where it guessed the name as if that were its way. The written tokens in the bill are now the mean of the three rounds (190, before: the first round, 197).

## 24 December 2026, after the fifth review round: one CPU run (whole_names.py), a check made after the results
The word search over the code cuts a name such as shard_experts at "_". With the whole name kept as one more word, the right file is among the first five for 56 of 64 questions by name (before: 36) with BM25 alone and wren's first query. The merged list, which is our tool, goes only from 51 to 54; by description nothing much changes. The loop was not run again with this search. The same script counts: first grep patterns that matched no line (wren 50 of 64, Claude Opus 3), what wren's short queries drop (in 15 of the 17 cases where only the full question brought both paragraphs, a dropped word stands in the missed paragraph), and the wrong answers among the comparison questions for which the loop, told to plan, had both paragraphs (54 of 173).
