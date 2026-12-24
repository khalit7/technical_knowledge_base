# Runs of lesson 17 (graphs: GraphRAG): the plan

Written on 2026-12-24, before any run. Later changes are dated at the end.

**Questions.** (1) A question about a whole library: does an answer made from a graph's groups and their reports beat one search? And is it the graph that helps, or only the reports? (2) A question that needs two texts: does walking the links of a graph beat one search with as much reading, and lesson 14's loop?

## Libraries
- **wren's library**: the 5,183 abstracts of SciFact (T/src/world). For the graph by hand, the extraction, merging, groups, global search, the judging and the bill.
- **Lesson 14's library**: 66,581 first paragraphs of Wikipedia articles (HotpotQA) with its 200 bridge questions, the same reader (Qwen2.5-7B-Instruct, "wren"), the same prompts, the same count of "right". Its saved runs are reused, not repeated. The graph is built from the text by the model, **not** from Wikipedia's links: HotpotQA's questions were written along those links. If the extraction of all 66,581 would take more than 35 minutes of the card, a smaller library is cut (all paragraphs of the 480 questions of lesson 14) and lesson 14's arms are run again on it.

## The graph
- **Extraction**: one call for each text, greedy, one prompt (graph.py), lines `thing | relation | thing`, at most 12 (abstracts) or 8 (paragraphs). No second pass ("gleaning"): it added almost nothing on the older page.
- **Check by hand**: 60 relations of wren's library, drawn with a fixed seed, at most one for each abstract, each read against its abstract by the author: right; wrong (says something the text does not say); or too vague to use alone.
- **Names**: rule 1, equal after lower case, without punctuation and "the"; rule 2, rule 1 and a plural s; rule 3, MiniLM cosine of the two names at least 0.9. For each rule: how many things become one, and of 40 random pairs that only this rule joins (seed 17), how many are really the same thing (by hand). The graph uses the loosest rule of which at least 36 of 40 pairs are right.
- **Groups**: Leiden, modularity, resolution 1, seed 17, on the largest connected part; a group with more than 400 things is split again the same way, once. Groups with fewer than 5 things get no report.
- **Reports**: one call for each group, from its relations (those between its best-linked things first), at most 6,000 tokens; at most 150 words.

## Global search and its rivals (wren's library)
40 questions about the whole library, written by Claude from one sentence that describes the library, before any answer is read. All answers by wren, at most 250 words, the same last instruction.
- `graph`: map (8 reports a call: points with a score from 0 to 100), then one call that writes the answer from the best points, at most 6,000 tokens.
- `search`: the merged list of lesson 7 with the question itself, abstracts until 6,000 tokens.
- `clusters`: no graph. k-means on MiniLM's vectors of the abstracts, as many groups as the graph has reports; a report for each from the abstracts nearest to its centre (at most 6,000 tokens), the same report prompt but for the word that names the input; then the same map and reduce.
**Judge**: Claude (`claude -p`, neutral wording), two answers side by side: which covers more of what the question asks about; which answers more directly. Each pair in both orders. Pairs: graph against search; graph against clusters. 160 calls. Counted: win rate as first and as second, and their mean; range over questions. A tie counts half. As a second judge, wren itself on the same pairs, to see the order effect in a small judge.
**Main comparisons**: graph minus search, "covers more"; graph minus clusters, "covers more". Directness and the lengths are reported beside them.

## A specific question (wren's library)
The 188 claims with a verdict: global search over the graph's reports against one search with 3 abstracts, wren, the same last instruction with lesson 14's three words (supported, contradicted, unable). Right verdicts, paired, linked claims drawn together.

## Chains (lesson 14's 200 bridge questions)
- `graph`: wren names the question's things; each is linked to the nearest name in the graph; weight starts there and flows along the links (personalised PageRank, half returns at each step); paragraphs in the order of the weight they collect. Links: things in one relation; a thing and the paragraph it came from; two names with MiniLM cosine at least 0.85.
- Two variants, chosen on lesson 14's 40 bridge questions for practice by "both came" in the first 6, a tie goes to the simpler: (a) the question's things only; (b) things and the first 20 paragraphs of the merged list, their weight 0.05 of the things' (HippoRAG 2's idea).
- wren reads the graph's first 3, 6, 15 paragraphs, and as many as lesson 14's loop (told to plan) read for the same question.
- `loop+graph`: lesson 14's loop, told to plan, whose search tool returns the graph's first 3 instead of the merged list's.
**Main comparisons**, both came and right (lesson 14's looser count, the same for every arm; the strict one beside it): (1) graph minus one search with as many paragraphs as the loop; (2) loop minus graph with as many. (3) loop+graph minus loop. 200 questions, paired, 95%, 10,000 redraws. A range that holds 0: we cannot tell.

## The bill
Tokens and seconds: extraction, reports; against vectors and word lists for the same library. One changed text: calls; and, on the computer, 20 times: take one random abstract out, group again: how many of the groups are no longer the same (same things). RTX 5090.

## Frontier model
`claude -p`, at most 200 calls in all: 1 for the questions, 160 for judging, the rest for a check of the judge with two equal answers and, if some are left, relations written by a stronger model for a few of the abstracts.

## 24 December 2026, before the counted runs
- The extraction prompt was written three times and tried on 14 texts, read by eye. The first (no example) gave lines such as "gender | impact | preventive care" and split names by underscores; the second put whole clauses into a thing. The third is the one used. The first version's 5,183 abstracts were extracted once and served to write the scripts; nothing of it is counted.
- On these trial relations: Leiden gives about 370 groups with at least 5 things (the largest 396), so a group's relations need up to 6,000 tokens; the limit of a report's input was raised from 3,000 to 6,000 tokens for both kinds of groups.
- The walk weights a starting name by 1 / (number of paragraphs that hold it), as HippoRAG does; a paragraph of the merged list in variant b gets 0.05 / its place.

**2026-12-24, 17:24 (before any answer to a question).** A report may now have 600 tokens instead of 300: 103 of the 196 reports from the graph had been cut off, since wren writes more than the 150 words that the prompt asks for. The same limit holds for the reports without a graph. The 196 cut ones were thrown away.

**2026-12-24, 17:45.** (1) The claims were asked again with room for 900 tokens instead of 400 in the last call: 13 of the 188 answers from the reports and 1 of those from the search had no verdict, most of them cut off or unfinished. The first count was 110 against 140 right. (2) The 60 relations were sorted into "says it", "a condition is lost" and "does not say it"; the planned third class, "too vague", was left out: vague but true ones count as "says it", and the page says so.

**2026-12-24, 18:07 (before any walk).** The prompt that asks for the names in a question was written anew after reading its replies to the 80 practice questions (it wrote names without spaces, general words such as "city", or the words of the prompt itself). It now has an example. If wren finds no name, the whole question is linked to the nearest thing.

A name that does not stand in the question (wren sometimes copied the example of the prompt, or guessed the answer) is dropped.

**2026-12-24, evening, after an expert's review (all results known).** (1) `groups.py seeds`: nothing taken out, 20 other seeds for Leiden; it shows that the edit is not what moves the groups. (2) "Right" on the page is lesson 14's strict count (inside the tags) for every arm; the looser one stands in the closed box. (3) Two comparisons were added that the plan did not name: the walk, and one search, with 15 paragraphs against the loop (equal tokens). (4) Ranges now draw questions that share a paragraph together (lesson 14's groups); before, `l17_results.py` drew them one by one. No verdict of a planned comparison changed.

**2026-12-24, night, second review.** The page counts right answers with or without tags again, for all methods alike; the strict count is in the closed box. `groups.py seeds` now also says how much of a group stayed together in one new group ("less than half stayed together", 18 to 33): the first measure (shared things by all things of both) also counted groups that were swallowed whole. `spaces.py`: what a rule without spaces would join (225 things; of 40 pairs, read by the author, an AI model, 37 right; wrong: "19 7", "is 5 3", "4 5 of patient").
