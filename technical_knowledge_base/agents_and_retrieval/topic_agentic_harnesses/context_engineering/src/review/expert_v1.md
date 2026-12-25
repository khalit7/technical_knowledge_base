# Lesson 6, expert review v1 (25 December 2026)
Scripts: review_work/expert_l6/ (recount.py, more.py, last.py, hour.py, lost.py). Sources read today.

## Errors
1. S8, A4: "in 625 of 1,289 cases its next call was exactly the same call again"; "45 of 516 cases, 9% instead of 48%". The counter compares only the path, so reading a cut file and then editing it counts as "the same". With the tool's name compared too: **595 of 1,289 (46%)** and **25 of 516 (5%)**; A4's other rows: 3 of 33, 1,032 of 4,050. Repair `after_a_cut` in analyse6.py. The conclusion holds, more strongly.
2. S7: "The cost is certain in any case"; "What we can tell is the price ... three times as many". Tokens read tripled; work and price did not. Computed by our server: 2.67 against 2.57 million (97% cached). See answer 1.
3. S6: "Not long work"; "not the end of long work, but of a big result". Nine of the 15 ended after 2 to 6 replies, but six after 17 to 31, where a journal took about half the room and work the rest. Say so. "Printed whole" is also wrong: asked for whole, cut at 20,000.
4. S6 aside: "Lesson 0 counts endings, so there the last three stand under ...". Published lesson 0 says 14 full windows, two of them cut-off replies. Only mistyped-card 5 is missing there ("too many calls").
5. S3 aside: "The nine others got less". Seven got less; two got more (refund-doubles 2 and 3), probably because a parallel try had just sent the same text.
6. S7: "did not suffer measurably from windows of up to about 670,000 tokens". 670,000 is one run of one task. HarnessTax (3 Dec 2026, B.3.7): Opus 5.5, 15 tasks, largest window 356,000 on average, compared with compaction at 167,000; success -2.2 points (-8.9 to 4.4). Same in A3.
7. S5: "looks back over at most 20 blocks of messages ... A round that adds more than 20 can miss it". It is 20 or more, and a run of consecutive tool results counts as one (Claude, prompt caching). "Below 512 (4,096 for the older Haiku 4.5)": 512 holds for the four models in the table; other older ones need 1,024 to 4,096.
8. A5: "Extends section 7 of the lesson, choosing what goes in": section 8.
9. S8: "one reply too late (reply 19)": the journal was printed at reply 17, so two replies later.
10. A3: "The first four ask questions about a text". Lost in conversation does not: six generation tasks, given in pieces.
11. S7, S8 never use the course's measure. Add: unchanged finch solves 88 to 108, so 99, 100 and 103 are "cannot tell"; 28 is worse. Tokens read vary by up to 15%, so 22.2, 23.6 and 27.6 against 25.2 are "cannot tell" too; 79.1 is more.

## Answers
1. **54 against 48 million.** Yes, longer: 4,296 replies instead of 3,982. Added text 4,296 x 11,820 = 50.8 million; the rest 28.3 instead of 25.2. And yes, mostly cached. At Opus 5.6 prices the added text costs $13.6 (written once per try) + $9.6 (cached) = $23, against about $17 for all other reading of the plain runs; uncached $203. Cheap per token, not free. Suggested: "Tokens read are three times as many; with a cache the bill grows less, but it grows."
2. **1,314** = 1,291 before reply 4 + the 23 tokens of reply 4.
3. **Worked sum** (hour-totals, Opus 5.6; A2 has it). Journal, 16,309 tokens, removed before reply 20, 11 replies to come: saved 16,309 x 11 x $0.20/million = $0.036. After the gap stand 664 tokens, now written instead of read from the cache: 664 x $4.80/million = $0.003. Worth it. First file, 903 tokens, removed before reply 30: saved $0.0002; 21,063 tokens after it: $0.101. A loss. (Slightly too high: the newest message, 564 and 132 tokens, is written anyway.)
4. **Decision.** finch keeps 20,000 characters and its short note. Neither 2,000 (100) nor the longer note (103; 23.6 million, 6% less) beats 108 by more than equal runs differ, in success or price; 500 is worse. The gains, 15 to 0 full windows and fewer repeats, are fewer wrong turns, which the rule does not count. Whoever wants no full windows must choose that goal first and run afresh.

## Doubtful
- Clock: fair for reading one request at a time, but the seconds include one token and overhead (shortest request 15 ms, 784 requests), so the factor for pure reading is above 5. One replay per task: say so in the main line.
- That the longer note was added after seeing results is said only in A1; add a clause. All set-ups are compared with another hold's plain run.
- S8 summary: that try first searched "17 March" and found nothing.
- Claude Code's limits still hold in today's docs; update the date.

## Correct
595/1,121/1,217/1,291; 4,224; 329,508, 301,248, 212,017; 90%; window shares; block table; replay table; all prices and ratios, OpenAI's rules, $1.32/$0.17, 2.15 and 1.7; 15 and 33 tries; solved counts, ranges, tokens per solved try; NoLiMa; A1, A2. The Qwen counts at Claude prices are plainly labelled. Old page: no lost section, table or closed box found (static comparison; labs not run); #rs8 leads to memory layers.
