# Checker v2: explain-back answers against the lesson (lesson 7, text v2)

Overall: no explanation contains a statement the lesson contradicts, and none adds a claim the lesson lacks. Every number the readers quote (3,317/3,251; 79.5/74.5/78.4; 36.9/46.3; 87.5/45.9/59.9; 52.7/59.0; 72.1/39.2; 142/72; 383/1,073; 986 ms; 175,512/236,544; 0.772; 1,024-token gate) matches the text. Gaps are omissions only.

## Section by section

- Where we are: correct and complete for the puzzle. Skipped: SGLang's 986 ms pause has a range (none to about 2 s), and the 2% throughput equality is only implied. Nothing added.
- 1 Runtime: correct. Skipped: vLLM sizes its room by a trial step at 90% of the card; the 14.3 GiB of weights subtracted between 7.0 GiB kept back and 9.37 GiB for the cache; vLLM with FlashAttention 2 at 9.73 ms; the "Tempting, but wrong" claim. The reader also omits that the Scheduler owns the cache. Nothing added.
- 2 Radix cache: correct. Skipped: the walk of the figure (308 shared tokens, 110 computed on turn 2); that the answer inserted is all but its last token; the parent becoming evictable once childless; 62 of 64 requests matching the formula (2 differ because the model's answer matched the script). Reader's "reuse capped at prompt length minus one" is right but its reason is only half given: the lesson says the last token's pass gives the first new token's scores.
- 3 Tree against blocks: correct. Skipped: the formula for blocks (floor), the first-turns example (308 vs 256), the all-or-nothing numbers (18 whole documents, otherwise 14 tokens; vLLM's 8 partial hits of 640 to 896), 4,032 tokens of room. Reader's "here a whole document" is the lesson's own statement.
- 4 Queue order: correct. Skipped: dfs-weight (86.6%, 1.5 s), the 88.5% ceiling, the roomy control (85.5 vs 77.5), the whole 192-question run (77.9 vs 49.0, 90.8), the 32-token thresholds, hrrn. "Nothing is waiting" in the reader's section 5 is a slight paraphrase (the lesson says nothing to admit, which also depends on free cache room).
- 5 Prefill-first: correct as far as it goes. Skipped: why it is the default (first token sooner, big matmul), the five-batch example, vLLM's first token "at the end of that same step". Quote worth checking: "It reads a long prompt in pieces (chunked prefill, lesson 5), and one prefill batch holds at most 4,096 new tokens." The reader's explanation says nothing about chunking, which is itself the sign of the gap below.
- 6 Trade: correct. Skipped: the SGLang-mixed tails ("first token p99 144 ms ... longest gap 86 and 109"), Little's law reason that FlashAttention 2 does not matter at 8 per second, the 256-user row, the count's steps (median between batch 4 and 5, 1,004 to 1,255 ms), the later-waves detail, the "Tempting" 12.9 ms p99 warning in full (the reader does state it).
- 7 Routing: correct. Skipped: why it matters (round robin, 323 vs 308 tokens), admission limits skipping a replica, the balanced option, the at-scale numbers, the check-yourself answer.
- Summary: correct. Skipped: the second half of the puzzle answer (27 tokens a request, scarce cache reverses), the 256-user row, the "when each engine wins" table, formulas.

## Where the lesson itself is probably unclear (from the explanations)

1. Section 5, chunked prefill under prefill-first. The lesson says a prefill batch is built first on every turn and decode runs only when nothing is to admit, then says SGLang "reads a long prompt in pieces". It never says whether decode steps run between the pieces of one long prompt. The reader's explanation drops chunking entirely and flags the question. Most important fix.
2. Section 6, "the summary's formula gives its pause": the formula appears only in the Summary, after the count that uses it. State the pause rule in section 5.
3. Section 1, the memory-fraction paragraph: a fraction "of the card" applied to memory free before loading, the chunk's role, and the weights subtraction are split between main line and aside. The reader keeps only "about 7 GiB kept back".
4. "The roof" (section 1, summary): the reader's flag that it collides with lesson 3's compute roof is credible, since the lesson means the weight read.
5. Section 4, the 192-question paragraph packs three runs together; the 64-request arrival-order stretch must be derived by the reader.
6. Section 3, why a leaf is a whole document in the scarce run: the reader had to infer it.
7. Section 2, the scripted answer: turn 2 stops at turn 1's prompt only because the trace is scripted; the reader's explanation omits this and so could read the tree as not reusing the model's own answers.
