# Cold read, lesson 6, text_v1

## Opening: "finch's try is over after two calls, and nothing it did was wrong"
1. **LOST AT:** None (main line). A small stumble: "Then it asks for the same file once more, a waste, but no error." No reason is given why it asks again. The reader must connect the caption ("finch shows the first 20,000 of a long result") with this; only section 8 suggests that a cut result makes the model repeat the call.
2. **UNEXPLAINED:** "input tokens" (in the error message; explained in 2). "Lessons 0 to 5" includes lesson 4, not needed here.
3. **EXPLAIN BACK:** finch is asked to repair a journal with lines written twice. It asks for the file, and the text sent grows from 629 to 16,961 tokens. It asks for the same file again, and the next text would be longer than 32,768 tokens, so the server refuses. No code was read or changed. Three of five tries ended this way. The lesson asks what the model sees at each step and what that costs.
4. **QUESTIONS:**
   - "Then it asks for the same file once more": why? Did it want the missing 9,388 characters?
   - "the server that runs the model refuses": why does finch not drop something and go on?
   - "maximum context length is 32768 tokens": is this fixed by the model or a setting of ours? (Section 1 says "as we run it", section 7 makes it larger; nobody says why it was not simply set higher.)
5. **MISCONCEPTION:** The model asked twice because it forgot the first reading.
6. **FOLLOW:** 5

## 1 Context window
1. **LOST AT:** None (main line).
2. **UNEXPLAINED:** Nothing serious. "Everything the model knows about this task is in the second" needs a look back to find what "the second" is. "A few marks between the messages" (figure caption): not said which marks.
3. **EXPLAIN BACK:** The window is the text the model can read at once, including the reply it is writing; its size is fixed, 32,768 tokens here. The word also means what is in it now. It holds tool descriptions, standing text, the task, the model's replies and the results. In the smallest task that is 476 + 83 + 36 + 147 + 549 = 1,291 tokens before reply 4. Over all 230 tries, results were 62%, the model's text 32%, the fixed beginning 6%.
4. **QUESTIONS:**
   - "Its size is a fixed number of tokens, 32,768 for finch's model as we run it": what fixes it, and what would a larger one cost us?
   - "It has no other place: no memory of the last reply": does the knowledge in its weights not count? (The page says "about this task", so only half open.)
   - "a result is as long as the file": but finch cuts at 20,000 characters, as the first caption says; is this sentence then true?
5. **MISCONCEPTION:** The window is a memory inside the model that fills up, not a text that the program sends.
6. **FOLLOW:** 5

## 2 Everything is read again
1. **LOST AT:** "together 4,224 # for a window that never held more than 1,314" (main line). 1,314 occurs nowhere else: the last number was 1,291. The reader must guess that reply 4 itself added 23.
2. **UNEXPLAINED:** "1,314". "in the middle (half of the tries read less, half more)" is explained. The figure's two labels ("this reply reads", "read so far, all replies") are clear.
3. **EXPLAIN BACK:** Tokens read = the length of the window at each reply, added over all replies. The smallest task: 595 + 1,121 + 1,217 + 1,291 = 4,224. With a beginning F and g tokens added per round, n replies read n·F + g·n(n - 1)/2, so the growing part goes with the square of n. In hour-totals 22,609 tokens at the end meant 329,508 read, and one result of 16,309 tokens, read 13 times, was almost two thirds. I could write all of this from the page.
4. **QUESTIONS:**
   - "so the program sends the whole list of messages each time": could the server not keep the list? (Answered partly in 3, "A common mistake".)
   - "Twice as long, 3.8 times the reading": is a task cheaper when split into two runs?
   - "One careless command makes up almost two thirds": what should it have done? (Answered in 8.)
5. **MISCONCEPTION:** The model does 15 times the work it needs to; the correction comes in the next section.
6. **FOLLOW:** 5

## 3 Prefix cache
1. **LOST AT:** the table's "known from before | 595 + 29 = 624" (main line). The text only spoke of the work done for tokens that are *read*. That the 29 tokens the model *wrote* were also computed and stored is never said in the main line; an aside of section 4 mentions it in half a sentence. Right after it, one must also guess that a block that is not full is not kept.
2. **UNEXPLAINED:** "vLLM" (only "our server"; enough). "576 tokens each": no reason for the odd number. "a set of numbers": left vague on purpose, acceptable.
3. **EXPLAIN BACK:** For each token the model computes numbers that depend on it and on all tokens before it, never on later ones. So work for an unchanged beginning stays right and the server can store it.
   1. The program sends the whole window.
   2. The server finds how much of its beginning it has seen: last window + last reply.
   3. It rounds down to whole blocks of 576 and takes these from the cache.
   4. It computes the rest and writes the reply; the new work is kept for the next time.

   Stored per block: the computed numbers of its tokens. Example, reply 3: known 1,193, two blocks, 1,152 cached, 65 computed. In all tries 90% came from the cache. **Could not write from the page:** how the server recognises a known beginning, and when stored blocks are thrown away (the first is sent to another course; the 5 minutes in section 5 concern providers only).
4. **QUESTIONS:**
   - "keeps this work in whole blocks, for this model 576 tokens each": why blocks, and why 576?
   - "the model still looks at it": if it still looks at cached tokens, is reading them really free of work?
   - "a store in which the server keeps the work": for how long, and is it shared between different tries and users? (Section 4 hints at sharing: "thousands of readers could share one front".)
5. **MISCONCEPTION:** With the cache, long windows cost nothing and the old text need not be sent.
6. **FOLLOW:** 4

## 4 Fixed front
1. **LOST AT:** "One line of 14 tokens, and not a single token comes from the cache any more." (main line). Section 1 just showed 476 tokens of tool descriptions *before* the standing text, and they did not change, so the reader expects some to be found. The explanation (476 < 576, first block not full) is only in the closed aside.
2. **UNEXPLAINED:** "a random number for the session" ("session" is new). "Fixed front: the beginning of the window, up to the newest message" clashes with the other uses: "fixed beginning" (6%, section 1) and "our front, the task, its own words" (summary) mean only tools and standing text.
3. **EXPLAIN BACK:** The beginning must be sent letter for letter the same, or everything after the change must be computed again. A clock renewed in the first line of the standing text took all cached tokens away: 7 times as many computed, 219 seconds of reading instead of 41, over 46 replayed tries. The same line at the end of each new result cost next to nothing. So: fixed things first, then only add at the end, and put changing things in the newest message. Random numbers, changing tool order, tools added mid-run and names in the first line break it too.
4. **QUESTIONS:**
   - "Do not rewrite, sort or shorten earlier messages at each step": is it all right to do it once in a while? (Section 8 comes back to it.)
   - "a tool added in the middle of a run": then what does one do when a tool is needed later?
   - "What does change goes into the newest message: the time, the state of the project": do old, wrong states then pile up and confuse the model?
   - "The server computes 7 times as much and needs 5 times as long for the reading": why not 7 times?
5. **MISCONCEPTION:** Any change anywhere empties the whole cache; or: the clock made finch solve less (nothing about solving was measured, since the model wrote one token each).
6. **FOLLOW:** 4

## 5 Price of a cached token
1. **LOST AT:** "A write here is kept for 5 minutes after its last use; one hour costs twice the input price." (main line, under the table). One must guess that "one hour" means a write that is kept for an hour. Otherwise the sum can be followed.
2. **UNEXPLAINED:** "Advanced, B2": the Advanced tab has not been introduced in the text. In the aside: "up to 20 blocks of messages" uses "block" in a second sense, right after the blocks of 576 tokens; "mark" is only roughly explained. "OpenAI's models from GPT-5.6 on" fine. When a token is charged as plain "input" rather than as a "cache write" is not said.
3. **EXPLAIN BACK:** Providers charge cached input at 1/10 to 1/40 of the input price; a write can cost a little more than plain input. Cost of reading with a cache = tokens of the last window × write price + (tokens read - last window) × cached price. For the long try: 22,609 × $5 + 306,899 × $0.20 per million = $0.11 + $0.06 = $0.17 instead of $1.32. The cache makes the square cheap but does not remove it. If the front changes each time, one pays the write price always, more than without a cache.
4. **QUESTIONS:**
   - "with some providers they cost a little more than ordinary ones": why does storing cost extra?
   - "In a much longer try they would be most of it": how long, roughly?
   - "you pay the write price every time: more than without a cache": can one switch caching off then?
   - "Claude Fable 5.2 ... 1/40": why do the ratios differ between models?
5. **MISCONCEPTION:** With the cache a long run costs a twentieth in total; in fact the new text is written at full price or more, and here the whole came to an eighth.
6. **FOLLOW:** 4

## 6 Full window
1. **LOST AT:** None in the main line. In the aside: "finch's limit of 30 calls ended the try ... Lesson 0 counts endings, so there the last three stand under ..." needs lesson 0's table, and "the last three" of this list is hard to identify.
2. **UNEXPLAINED:** Task names in the aside ("not-rounded", "two-breakfasts", "drawer-cents") are never introduced; harmless.
3. **EXPLAIN BACK:** When the text sent plus the reply reaches the limit, the work ends in one of two ways: the server refuses the text (12 tries) or the reply is cut off while being written (3 tries). Changes on disk stay; two of the 15 were solved. In all 15 the window held a result cut at 20,000 characters, a journal printed whole, so big results and not long work filled it. A larger window helps, but each token is still read and paid for at each reply, and size does not say how well the model works with much text.
4. **QUESTIONS:**
   - "finch cannot do anything with it and ends the try": why not? Could the program not remove a result and send again?
   - "models of December 2026 have up to a million tokens": then why do we run ours with 32,768?
   - "Of all 230 tries only 33 contain such a result": what did the 18 others do right?
5. **MISCONCEPTION:** The big results are proved to be why these tries failed (only the aside says that this is not known).
6. **FOLLOW:** 5

## 7 More text, worse work?
1. **LOST AT:** None (main line).
2. **UNEXPLAINED:** "HarnessTax", "NoLiMa" are names of studies, clear as such. "shared no words with the question": why this matters is not said. "a strong model": not said which.
3. **EXPLAIN BACK:** Context rot is the name for a model doing worse at the same task with more text in its window. It has been shown for questions about a text (11 of 13 models under half their score at 32,000 tokens), and it is less clear for agents. finch got 12,000 tokens of unneeded code in front, with the window enlarged by as much, and solved 99 instead of 108 of 230. The range, found by drawing whole tasks again and again and keeping the middle 95%, goes from 12 points fewer to 4 more and contains 0, so the two cannot be told apart. The tokens read rose from 25.2 to 79.1 million.
4. **QUESTIONS:**
   - "The cost is certain in any case": is it? The added text is a fixed front, so by sections 3 to 5 nearly all of it comes from the cache at a tenth or less. How much dearer was it really, in time or money?
   - "The added text was read at every reply: 79.1 million tokens": 12,000 tokens for each of about 4,000 replies (3,752 later ones plus 230 first ones) is some 48 million, not 54. Were the runs longer too?
   - "long tasks with a strong model did not suffer measurably": would a weak model like finch's?
5. **MISCONCEPTION:** "We cannot tell" is heard as "more text does no harm".
6. **FOLLOW:** 5

## 8 Choosing what goes in
1. **LOST AT:** "It pays for a big result with many replies still to come, and it is a loss for a small one near the end (counted in Advanced, A2)." (main line, move 3). "It" follows a sentence about the server, and the weighing (saved reading against computing everything after the gap anew) is not spelled out. The reader has the parts but must do the sum alone. Before that, a smaller stop: the table's column "out of calls", whose limit (30 calls) is named only in a closed aside of section 6 and in the summary.
2. **UNEXPLAINED:** "out of calls" (see above; known from lesson 2's summary as "about 30"). "The fourth row is explained below": a row one must skip. "range -5 to 12": the sign changes meaning against section 7, which wrote "12 points fewer to 4 points more". "dear" in the sense of expensive. "Aider" (a name without a clause saying what it is). "sed -n '59,99p'" is known from the shell.
3. **EXPLAIN BACK:** One decides for each piece whether it enters, how much of it, and how long it stays. Move 1: the model reads only a part, for example grep gives 27 lines instead of 20,000 characters. Move 2: the program cuts a result and says so. With 2,000 characters finch solved 100 (cannot be told from 108), with 500 only 28; no window was full; after a cut the same call came again in 48% of cases, and a note that says how to read on brought this to 9%, with 103 solved. Move 3: old results are left out later, but everything after the gap is new to the server. **Could not write from the page:** when move 3 saves anything, as a rule with numbers.
4. **QUESTIONS:**
   - "Neither count can be told from the 108 and the 25.2 million": so is a lower limit worth having at all? Which limit does finch keep? The page never says.
   - "This was up to line 59. To read on ... '59,99p'": why line 59 again, and why only about 40 lines?
   - "80 tries fewer are solved": would the better note have saved the 500-character setting too?
   - "in 625 of 1,289 cases its next call was exactly the same call again": why does a model repeat it when told that the text was cut?
   - "Another way is to give the model a map of the project": does that not enlarge the fixed front?
5. **MISCONCEPTION:** Shorter results mean fewer tokens and better work. The page denies both, but the heading and the core idea ("cut the result") sound like advice that was shown to work.
6. **FOLLOW:** 4

## Summary for later
1. **LOST AT:** None. "the wall of the first page is gone" needs a second reading ("the first page" = the opening of this lesson).
2. **UNEXPLAINED:** "compaction", "skills" (named only as the next lesson's title). "our front" here is without the task, unlike the definition in 4.
3. **EXPLAIN BACK:** The model sees all that is sent and nothing else, and all of it is read at each reply, so reading grows with the square of the number of replies. An unchanged beginning need not be computed again and is charged at a tenth to a fortieth, but takes the same room. With the 2,000 limit and the better note, written-twice held 3,526 tokens where it had held 16,961, and three of five tries were solved instead of one, too few to prove a gain.
4. **QUESTIONS:**
   - "though finch's limit of 30 calls ended the try": why did it go on after the repair was right?
   - "With all this care a long task still fills the window some day": with a million tokens, how often does that really happen?
5. **MISCONCEPTION:** The better note is shown to raise the number of solved tasks (3 of 5 against 1 of 5), although over all tasks it was 103 against 108.
6. **FOLLOW:** 5

## End
**Three places most likely to make a newcomer give up**
1. Section 8, moves 2 and 3: a four-row table with a row explained later, a column ("out of calls") whose limit is not stated, several "we cannot tell" in a row, then a rule for move 3 without its reason. The reader ends without knowing which setting to choose.
2. Section 3, the block table: written tokens count as "known", and unfinished blocks do not count, and neither is said.
3. Section 4, "not a single token comes from the cache": seems to contradict the order of the window shown in section 1; the answer is in a closed aside.

(Section 5's price list with its long note is a close fourth.)

**The single change that would help most:** end section 8 with a plain decision: what finch does from now on (which limit, which note), why, given that success and tokens did not change measurably (no full windows, the same call repeated 9% instead of 48%), and one worked sum for leaving out an old result (tokens saved × replies to come, against the tokens after the gap that must be computed again).

Two small repairs worth making at the same time: one sentence in section 3 ("what the model wrote was computed too, and is kept; a block that is not full is not"), and one in section 4 ("the tool descriptions before the clock are 476 tokens, less than one block").
