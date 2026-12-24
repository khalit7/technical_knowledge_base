# Plan of lesson 16's runs, written on 2026-12-24 before any of their answers existed

wren is the course's Qwen2.5-7B-Instruct, greedy, bfloat16. Its settings file allows 32,768 tokens; its makers claim 131,072 with an extra setting for the positions (YaRN), which is not used here. Nothing in this folder uses more than 32,768. All prompts put the texts first and the question last, so that a stored prefix can be reused; the course's earlier prompt has the claim first, so small differences from earlier counts are expected and will be reported. Everything runs once, in vLLM. Ranges: 95%, 10,000 redraws, paired; claims that share a marked abstract are drawn together, needles that share a landmark are drawn together. A range that holds 0 is "we cannot tell".

## A. One fact in a long prompt
200 made-up sentences, "<name>'s flat is next to <landmark>.", 50 landmarks x 4 names. Text around it: abstracts of SciFact in 10 random orders, without any abstract that names one of the cities or landmarks. Two questions for each: with shared words ("Whose flat is next to the Eiffel Tower?") and without ("Who lives in Paris?"). "unknown" is allowed as an answer. Right: the answer holds the surname.
- A1, length: the sentence alone, then 1, 2, 4, 8, 16, 30 thousand tokens; the sentence at 10, 30, 50, 70 or 90% of the text (40 each), the same place at every length. Main comparisons: 30k against 1k, for each question; and the difference of the two drops.
- A2, place: 30k, the sentence first, in the middle, last. Main comparisons: middle against first, middle against last, for each question.
- A3, look-alikes: 8k, with ten more sentences of the same form about other names and landmarks, against A1's 8k.
- A4, a frontier model (Claude Sonnet 5.6 through `claude -p`, no tools, neutral system prompt): the question without shared words, 40 landmarks at 30k (the same prompts as wren's), 20 at about 150k.

## B. Near misses against noise
The 188 claims with a verdict. The marked abstracts with evidence, plus others up to 10, 30 or 60 abstracts in all. The others are either near (highest in the merged list, not marked) or random (not in the first 200 of the merged list). The marked ones stand at the same random places in both. Also the marked ones alone. Right: the verdict. Main comparison: near against random at 60; the others are secondary.

## C. Search against everything
All 300 test claims in 30 groups of 10. A group's library: every marked abstract of its claims, filled with random others to 15, 30, 60, 80 abstracts (nested). Everything: the whole library in the prompt. Search: the first three of the merged list made inside that library. Main comparison: everything against search at 80, on the 188; also on the 112 ("Unable" is right) and the 300. Tokens are counted.

## D. Search generously
The full library of 5,183: the first 3, 10, 30, 60 of the merged list. Main comparison: 30 against 3 and 60 against 3, on the 188; also the 112 and the 300. "Decide per question": 3 first; where the answer is "Unable to answer", the answer with 30 counts instead. Worked out from the saved answers, no new run.

## E. Memory
LongMemEval (S, cleaned; MIT): the 72 questions about a fact that changed and the 64 about a fact the user said once; questions made to have no answer are left out. Full history: about 48 dated conversations, about 105,000 tokens: does not fit. Short history: the conversations with the evidence, plus random others of the same history, in order of time, up to 24,000 tokens.
What the model reads, for the short history: nothing; everything; the first 5 rounds (one user message with its reply) of a merged search, in order of time with dates; a written summary of each conversation (wren writes it, one conversation at a time, without knowing the question). For the full history: the newest conversations that fit into 24,000 tokens; the first 5 rounds; all summaries.
Main comparisons: short history, everything against 5 rounds, everything against summaries; full history, 5 rounds against the newest, 5 rounds against summaries; the two kinds of question apart.
- E2, the fact that changed, 5 rounds from the full history: in order of time with dates (as above) against order of score without dates; and with dates plus the rule "If the user said different things at different times, the latest one counts." Only questions about the present value (rule: no "previous", "before", "earlier", "initially", "used to", "when I just", "first three months" in the question).
Judge: Claude Sonnet 5.6, in lists of up to 40, told the question, the right answer and the given answer, not which way it was made; 60 judgements are checked by hand first, blind.

## T. Seconds
One request at a time on an RTX 5090, vLLM: time to the first token and to the last for 3 and for 80 abstracts, the 80 read anew and with the stored prefix; 10 claims, medians.

## Claude's budget
At most 150 calls: 60 for A4, the rest for judging.

Changed on the same day, before any run: the largest prompts of B and D were first planned with 90 abstracts; the longest did not fit into 32,768 tokens, so B and D stop at 60 and C at 80.
Two claims (274, 1359) still have too long texts at 60: their last unmarked passages are left out until the prompt fits.

## Second version of part A's prompt (2026-12-24, after A1 had been read, before anything else of part A)
The first prompt ended "If the text does not say it, answer 'unknown'." With it wren answered "unknown" to the question without shared words even when the text was the one sentence (2 of 200 right): it follows the letter, and the text indeed does not say who lives in Paris. So that question had no height to fall from, and the comparison of lengths says nothing about length. New ending for both questions: "Answer with the name of one person from the text, nothing else." A1 is run again with it (jobs A_length2), and A2 and A3 are run only with it. The comparisons stay as planned. The first run's results for the question with shared words are kept and reported as what they are: the same test with leave to say "unknown". Claude was asked with the first ending.

## Added after parts A1, C and D had been read (2026-12-24)
- C2, not in the first plan: of the 188 claims, wren was right with search and wrong with all 80 abstracts on 39. Claude Sonnet 5.6 gets the same 39 prompts with all 80. Question: does a frontier model overlook the evidence in the same places? The claims are chosen for wren's failure, so the count says nothing about Claude's rate on all claims. 39 calls.
- T also times the claim of section 1 (873), each way five times.

## After the first review (2026-12-24), no new run
- Section 7's example was changed. The first one (07741c45, the sneakers) has a plan, not a fact, in its newer round. The new one, 7401057b, is taken from the 5 of the 48 that went wrong with dates: it is the only one of them where the newer round states the new value as a fact, on a later day, and wren gave the old value.
- `recount.py`, from saved answers: the needles' ranges with whole texts redrawn, how far back the newest conversations reach, notes that held the answer, plans among the 48.
- The planned comparison of E2 is the one on all 59 questions about the present value. The 48 for which both versions were found were picked out afterwards.
