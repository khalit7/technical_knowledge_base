# Lesson 12: what is run, written before any result was read (24 December 2026)

Prompts were read and changed (three rounds) only on sets that are not counted: 25 to 60 of the 320 unused training claims, 60 QReCC follow-ups, 50 HotpotQA questions, 20 QASPER questions (`ask.py read`). They are fixed now. All text is written by wren's model (Qwen2.5-7B-Instruct, greedy). One HyDE passage for each claim, unless said.

Known before the plan: the place of the marked abstract with the claim itself, for every search (the world's runs). The opening claims are chosen from those that no search has in the first three.

## 1. Claims (SciFact: the 188; also the 300; and as a second look the 260 unused training claims whose prompts were not read)
Questions to the search: the claim; `rewrite` (one rewriting, replaces the claim); `wordings` (claim + three wordings, lists merged by RRF, k = 60); `hyde alone` (the passage replaces the claim); `hyde + claim`: vectors: the average of the two vectors (as HyDE does), BM25: the claim's words five times and the passage's once (as Query2doc does).
Searches: BM25, MiniLM, bge-small, Qwen3-Embedding, merged (BM25 + MiniLM, RRF, k = 60: wren's search since lesson 7).
Measures: nDCG@10, and claims with a marked abstract in the first three. Ranges: 10,000 redraws, plain and with linked claims (claims that share a marked abstract) drawn together.
- **Main comparison: hyde + claim against the claim, wren's merged search, nDCG@10, the 188.** "Better" only if both ranges are above 0 and the 260 do not contradict it.
- Second question: do weak searches gain and strong ones lose (2309.08541)? hyde + claim minus claim for the five searches, and after Qwen3-Reranker.
- After the reranker, two ways: (a) it reads the claim, over the first hundred that the changed question found; (b) it reads claim and passage, over the first hundred that the claim found (that study's way). Merged search and BM25.
- NFCorpus, 323 questions: the same without reranker.
- Luck of the draw: eight passages drawn at temperature 0.7 for each claim; the spread of the eight results, and the average of all eight vectors. MiniLM.
- wren's verdicts on the 300 (right of the 188, of the 112) from the first three of the merged search with: hyde + claim, wordings, rewrite. Baseline: the claim (133 of 188).

## 2. Leakage (the 188, their greedy HyDE passages)
Rule of 2504.14175: a passage is matched if one of its sentences, not a repetition of the claim (ROUGE-2 at least 0.95), follows from one of the marked evidence sentences. Judge: Qwen2.5-14B-Instruct with that paper's prompt. Two additions, fixed now: (i) **our stricter rule**: the sentence must not follow from the claim alone; (ii) control: the same passages against the evidence of another claim (each claim gets the evidence of the next one in a shuffled order, never one sharing an abstract). 50 judgements are checked by hand, 25 yes and 25 no, drawn at random.
A check without a judge: a number (two digits or more, not a year from 1900 to 2030) that stands in the passage and in the marked abstract but not in the claim; control: the same against the other claim's abstract.
Then: hyde + claim minus claim, nDCG@10, for matched and unmatched claims (merged, MiniLM).

## 3. Follow-ups (QReCC / QuAC, `prep_followups.py`): 829 conversations, one follow-up each
Library: 3,584 chunks of 1,000 Wikipedia sections. Found: the chunk in which QuAC marks the answer is among the first three. Questions: the follow-up alone; all earlier questions and the follow-up pasted together; wren's rewriting; the person's rewriting. BM25, MiniLM, merged. **Main: wren's rewriting against the follow-up alone, merged.** Second: against pasting; against the person.

## 4. Two-part questions (HotpotQA, 950 questions, the world's 9,760 paragraphs, merged search)
Both needed paragraphs among six handed over. Question: its first six. Split: the two parts take turns, three each, doubles skipped and refilled. Split, RRF of the two lists. Question and both parts taking turns. **Main: split, taking turns, against the question.** By kind: comparison, bridge.

## 5. Dates (QASPER, 100 questions, each with six kinds of date)
wren fills in from_year, to_year, month. Counted: is the filter exactly right; does the paper that holds the answer survive it; how many of the 281 papers survive. Then with a check: every number that does not stand in the request is thrown away.

## 6. Does it need a search? wren says "memory" or "search" for each of the 300; compared with whether its verdict from memory is right when it must choose (world runs).

## 7. Time: 50 requests one after another for each kind of rewriting, RTX 5090, vLLM, nothing else on the card.

---
Added on 24 December 2026, after reading out/followups.json (pasting all earlier questions found more than wren's rewriting) and before reading what follows:
**3b. A change of subject.** Every QReCC conversation stays with one Wikipedia section, and its first question names it; that favours pasting. So each of the 829 conversations gets another conversation in front of it (the next one in a shuffled order, with its question), as when a person changes the subject in the same chat. Arms: pasting all questions; wren's rewriting from all messages. Same prompt, same library, same follow-ups. Compared: pasting against wren, merged, first three.
**A correction of ours, 24 December.** The first run of search.py, followups.py and hotpot.py merged only the first 100 of each list. wren's own search (the course's rrf-minilm) merges the first 1,000. The script's own check showed it: only 251 of 300 merged lists equalled the course's. All were run again with 1,000; numbers of the first run are not used.

---
Added on 24 December 2026, after the expert review of the first draft, before the runs that follow:
**3c. Pasting, corrected.** `followups.py` pasted only earlier messages that end in "?"; that lost 220 of 2,935 questions and added a few answers. `followups2.py` pastes every earlier question of the conversation, from QuAC. Its numbers replace the old ones on the page.
**3d. The first question as typed.** QReCC's editors put the subject's name into most first questions; people in QuAC typed "Are there any other interesting aspects about this article?". So the first message is put back as QuAC has it, and both arms run on the same conversations: pasting, and wren's rewriting (same prompt, answers as in QReCC), without and with another conversation in front. Main comparison: wren's rewriting minus pasting, first three of the merged list, no change of subject. The reviewer had already found 530 for pasting; wren's number was not known.
**1b. Ten reranked.** wren's search since lesson 8 has the first 10 of the merged list reranked, not 100 as planned here. Computed afterwards from the saved scores (by the reviewer, then in `score.py`): the same comparisons with 10.

Added on 24 December 2026, after the second expert review:
**3e. All messages pasted.** wren's rewriting reads questions and answers; 3c and 3d pasted only the questions. The reviewer pasted exactly the messages that wren read and found 719 (first question as typed) and 356 (subject changed as well), against 653 and 569. We run the same arm in `followups2.py`, so it was not planned beforehand. Also counted: how many of these long queries exceed the 256 tokens that MiniLM reads (the rest, with the follow-up at the end, is cut off), and the numbers for BM25 and MiniLM apart, since BM25 cuts nothing.

Added on 24 December 2026, after the third expert review (counts from saved judgements and lists, no new model run): in `leak.py` how many made-up abstracts have a sentence that follows from the claim itself, for true and for false claims; in `two_part.py` which texts stand before the two needed ones when the lists are merged by points.

Added on 24 December 2026, after the fifth expert review: `correlates.py`, which word of one wording brought the CR abstract to the first place by BM25 (one claim, a look after the results).
