# Lesson 7, expert review v1

## Errors
1. **"Compaction helped: 15 tries more" (5) against "The gap of 7 points alone proves little" (6).** Same numbers, two standards.
   - The pairing is real: all 130 beginnings are identical, event by event. 21 tries differ, 18 for compaction, 3 against (p = 0.0015; by whole tasks 0.006, about 0.03 after five planned comparisons).
   - Sentence: "From the same beginnings, compaction solved 18 tries that stopping at 8,000 did not, and lost 3. That is probably more than chance, but it is one batch, and we did not measure how far two unchanged continuations differ."
   - Early against late: 9 to 24, by tasks p = 0.026, about 0.13 after five. "Not better" holds, "worse" does not.
2. **"'nothing done' ends exactly where the others go on" (5).** False: 8,000 against 6,000 (Q3).
3. **"It was not cheaper either" (6).** Not shown. Early reads less (13.2 against 15.2 million). "Computed" is inflated by our server, whose cache found almost nothing for summary requests: 2.04 of the 5.37 million, early 2.49 of 6.13. Without them: 3.3 against 3.6. Say "price: cannot tell".
4. **"twelve models went on from their own summaries" (2, aside).** Twelve models wrote summaries; one fixed model per benchmark continued (arXiv 2611.25673).
5. **HarnessTax (6).** At 64,800, Claude Code's guard against repeated compaction ended 15 of 45 runs, counted as failures. Without them: 64 against 77% on the same 13 tasks.
6. **"the runs cost 20 to 23% more" (7).** That is for model-written files; for people's files at most 19% (2602.11988v3).
7. **"it cannot be wrong" (4, answer).** A test result is out of date after the next edit.

## Doubtful
- 25 of 47: I read all 47 and also get 25 (judged by hand, one reader). Four contradict themselves, saying the change is still to be made: points-before-shelf 1, not-enough-of-107 3 and 4, tax-too-high 5. Write "reports a change as made", not "finished".
- Notes are unpaired (28 up, 32 down): separate that row.
- Section 8: say what clearing does to an opened skill (Claude Code puts back 5,000 tokens each, 25,000 in all). Add Vercel's 100% for an index in AGENTS.md.
- "Every old result": those up to 200 characters stay. Opening: till.py was first read at call 7.

## Newcomer's questions
**Q1.** One finch setting differs: results cut at 6,000, not 20,000 characters. Seeds (1 to 5), model, window and 30 calls are the same. Also different: lesson 7's own loop, server start and hour. Only 19 tries first part at a cut result, 115 in the model's own text. 26 better, 18 worse, p = 0.29: cannot tell.

**Q2.**
| number | counts |
|---|---|
| 6,000 characters | longest result shown |
| 6,000 tokens | room is made above this |
| 6,288 / 6,616 tokens | the request that triggered it: our try / the notes try |
| 8,000 tokens | end of the window |
| 130 tries | ever above 6,000 (100 never) |
| 104 of them | reach 8,000; 26 end before |
| 47 of 130 | first summaries with no edit before them |

47 is also what compaction solved of the 130, and the tries that never opened RULES.md. Notes: own tries, 125 cleared.

**Q3.** Shared: every message and file up to the first request above 6,000. Then "nothing" goes on unchanged to 8,000; the others change window and seed. The other 100 tries are identical, so chance has less room: with 21 differing tries, about 9 either way (my estimate). Lesson 3's 9 points are for whole separate batches.

**Q4.** Tokens read, as in lessons 3 and 6, with a warning: cached tokens cost a tenth to a fortieth, so fewer read is not cheaper. Move "computed" to A1 and name the fault.

## Correct
All table counts, ranges and example numbers; the author's check passes. SkillsBench, Vercel, stale files, JetBrains, Freehand, Claude Code and API defaults match their sources today. Not checked: OpenAI's encrypted item, the older pages' own measurements.

## Old material
B4, B5, B7 and B8 are carried over and may go. #rs8 exists here (not tried in a browser), but three pages link to the old address: agentic_retrieval, langchain_and_langgraph, context_language_models. B0, B9, B10 and B11 name the removed parts: repoint them. B0 and B10 then still make sense; cut B11's memory items (now B5 here).
