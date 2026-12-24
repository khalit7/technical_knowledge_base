# The last page's one run: wren as it ends the course, against wren as it began. Written 2026-12-24, before any of its answers existed

Why: lesson 8 counted the reranked list with the old prompt (222 right of 300), lesson 13 the four-line prompt on the merged list without reranking (222). Nobody counted both together, and that is what "What wren would use" adds up to.

wren: Qwen2.5-7B-Instruct, bfloat16, greedy, 220 new tokens at most for the old prompt, 700 for the four-line one (lesson 13 asked cut answers again with 700).

## Two arms, asked in the same run
- **start**: BM25's first three abstracts, the course's old prompt (verdict first, may say "Unable").
- **end**: merged list (BM25 and MiniLM, RRF, k = 60), its first 10 put in order by the large reranker (Qwen3-Reranker-0.6B), first three, lesson 13's four-line prompt, wording F.

## Claims
- The 300 test claims: 188 with evidence (124 supported, 64 contradicted), 112 without.
- Lesson 13's second set: 211 training claims with evidence and 164 without, none of which shares a cited abstract with a test claim or with the claims on which the prompt was worded.

## Questions
1. Main: right answers of all 300, end minus start ("Unable" is right for the 112).
2. The same on the second set, all 375. It says whether 1 repeats.
3. Apart: supported, contradicted, without evidence, on both sets. Planned as a description; a single row that leaves out 0 while 1 does not is reported as what it is, one row of three.
4. On the 188: at which step each claim is lost (found in the first 100, among the first three, read rightly, exact quote from an abstract with evidence), as in lesson 13, for the end arm.

Paired differences, 95% ranges from 10,000 redraws, claims that share a marked abstract drawn together (that range decides). A range that holds 0: "we cannot tell". Run once; no setting is changed afterwards. Beside it, from the lessons' saved answers and not asked again: memory (old prompt), BM25 with the old prompt, the merged list with the old prompt, reranked with the old prompt, merged with the four-line prompt.

# Second run: the start that the page recommends. Written 2026-12-24 20:20, before any of its answers existed

Known already: the first run (start 212 of 300, end 223; 125 and 156 of the 188; 256 and 279 of 375) and the lessons' counts, among them BM25's first hundred reranked with the old prompt (223 of 300, lesson 8). Why: the page recommends words plus the four-line prompt, and that was never counted. And a reviewer pointed out that words plus the reranker, without vectors, had as many right as the whole chain.

Same wren, same token limit (700), same batches of 24, same order of claims as arm "end". Same reranker as before (Qwen3-Reranker-0.6B); for the 164 claims without evidence of the second set the scores of BM25's first hundred do not exist yet and are made now.

## Two new arms
- **words + form**: BM25's first three, the four-line prompt F. The recommended start.
- **words + reranker + form**: BM25's first hundred put in order by the large reranker, first three, prompt F.

## Main comparisons, each on all 300 and on all 375, paired, linked ranges as above
(a) the recommended start minus the old start (what the prompt does alone, on words);
(b) the last set-up minus the recommended start (what merging and reranking ten add);
(c) the last set-up minus words + reranker + form (what the vectors add).
A range that holds 0: "we cannot tell". Everything else is "looked at": the groups (supported, contradicted, no evidence marked), words + reranker + form minus the recommended start and minus the old start, and at which step each of the 188 is lost.

The 375 are not fresh: lessons 7, 8 and 13 used them (or the 211 among them) before.

## One claim
Claim 48, prompt F, asked three ways: the last set-up's three with the study moved in front (the study, then its first two); the study alone; and BM25's three, where the study stands first (part of arm one). It tests the repair of section 3. One claim, so it says nothing about others.
Reported whatever it shows. Run once.
