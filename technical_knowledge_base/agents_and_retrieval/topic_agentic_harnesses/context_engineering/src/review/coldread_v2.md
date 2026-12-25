# Cold read, lesson 6, text_v2

## Opening: "finch's try is over after two calls"
1. LOST AT: None. Soft spot (main line): "predict which of them a server has to compute again" uses "compute again" before the idea exists; it reads as a promise, so it does not stop me.
2. UNEXPLAINED: "server" is only "the server that runs the model" (known from lesson 1). "context length" stands only in the quoted error and is clear from it. The third bar as "our sum" is explained.
3. EXPLAIN BACK: finch was asked to repair a total that came from doubled lines in a journal. It printed the journal, was shown the first 20,000 characters (about 16,300 tokens), and asked for the same again. The texts sent were 629, then 16,961 tokens; the third was over 32,768 and the server refused it. No code had been read. Three of five tries ended so.
4. QUESTIONS:
   - "The third time the program turns to the model, the server ... refuses": lesson 2 said that a program looks at its budgets, "room" included, before each reply. Why did finch not notice?
   - "gets the same beginning again": why did the program send the same text twice, and could it not have refused the repeat?
5. MISCONCEPTION: that the file itself was too long for the window. It was the second copy that broke it.
6. FOLLOW: 5

## 1 Context window
1. LOST AT: None.
2. UNEXPLAINED: "A few marks between the messages" (caption; what marks is not said). Everything else is defined.
3. EXPLAIN BACK: The window is what the model can read at once, together with the reply it is writing; the word means both the room (32,768 tokens) and its present content. The model knows nothing about the task beyond the content. In the smallest task it holds 476 tokens of tool descriptions, 83 of standing text, 36 of task, 147 of the model's words and 549 of results: 1,291. The first 595 are there at the start and the rest only grows. Over 230 tries, 62% of the final windows were results, 32% the model's text, 6% the first parts.
4. QUESTIONS:
   - "Its size is a fixed number of tokens, 32,768 for finch's model as we run it": who fixes it, the model's makers or us? Could we just set it higher? (Section 7 does make it larger, without saying how.)
   - "It has no other place": what about what it learned in training? The sentence says "about this task", but a newcomer may ask.
5. MISCONCEPTION: that the window is a memory inside the model, which the program fills bit by bit.
6. FOLLOW: 5

## 2 Everything is read again
1. LOST AT: None in the main line. The formula n·F + g·n(n - 1)/2 is given with its sum and a worked example.
2. UNEXPLAINED: "round" (as in "each round adds g"; lesson 2 called it a lap). "in the middle" is explained in brackets.
3. EXPLAIN BACK: Tokens read = the window's length at each reply, added up over all replies. Calculation: window before reply 1 is F; each later window is the one before, plus the reply, plus the result; add all of them. Smallest task: 595 + 1,121 + 1,217 + 1,291 = 4,224. With a start F and g added per round, n replies read n·F + g·n(n-1)/2, so the growing part goes with the square of n. In the long try, 22,609 tokens stood in the window at the end but 329,508 were read; one result of 16,309 tokens was read 13 times and made almost two thirds. I could write all of it from the page.
4. QUESTIONS:
   - "The model keeps nothing from one reply to the next": why is it built so? Could the server not keep the conversation? (Section 3 answers half.)
   - "Twice as long, 3.8 times the reading": is it then cheaper to split a job into two short runs?
5. MISCONCEPTION: that 329,508 tokens had to fit into the 32,768 window.
6. FOLLOW: 5

## 3 Prefix cache
1. LOST AT: None as a full stop. Nearest (main line): "Our server, vLLM, keeps this work in whole blocks, for this model 576 tokens each". I can use the rule, but why blocks, and why 576, is not said, not even in the aside.
2. UNEXPLAINED: "vLLM" (only a name); "a set of numbers" (what they are for; deliberately loose).
3. EXPLAIN BACK: The server keeps the work done for the beginning of a text. A token's numbers depend on it and on everything before it, never on what follows, so work for an unchanged beginning stays right.
   Loop: (1) the whole text arrives; (2) the server finds how far its beginning equals text already computed: the last window plus the reply written after it; (3) it rounds that down to whole blocks of 576; (4) these come from the cache, the rest is computed; (5) full blocks are kept, a block that is not full is not. Reply 3: 1,121 + 72 = 1,193, 2 blocks, 1,152 cached, 65 computed. Reading grows with the square, computing about as the window; cached tokens still take room.
   Could not write: how the server recognises an equal block, and when stored blocks are thrown away (the first is referred to another course).
4. QUESTIONS:
   - "a store in which the server keeps the work": how long, and what if the store is full?
   - "the model still looks at it": if it is still looked at, what exactly is saved, and is a cached token free for our server?
   - "a block that is not full is not kept": why blocks at all?
5. MISCONCEPTION: that a cached token no longer needs to be sent, or no longer counts against the window. The page fights both.
6. FOLLOW: 4

## 4 Fixed front
1. LOST AT (main line): "the reader's name in the first line when thousands of readers could share one front." Up to here the cache was between the replies of one try. That different people's conversations can use the same stored work is new and not said; also "reader" (of what?) seems to mean the user.
2. UNEXPLAINED: "a random number for the session" ("session"); "share one front"; the table's "as recorded" is explained, "no clock" in the figure is the same thing under another name.
3. EXPLAIN BACK: The front (tool descriptions, standing text, task) must be sent letter for letter the same, and text only added at the end. A changing clock line at the top makes everything after it new. In 784 replies sent again, the cached tokens fell from 4,056,768 to 0, computing grew 7 times and reading time from 41 to 219 seconds. The same line at the end of each new result cost next to nothing. So: constant parts first, then only add, changes in the newest message.
4. QUESTIONS:
   - "a tool added in the middle of a run": what do I do when I need another tool half-way?
   - "Everything after the clock has another text before it": does the model answer differently or worse because of the clock's place, or is it only cost?
   - "Do not rewrite, sort or shorten earlier messages at each step": and once in a while? (Answered in section 8.)
5. MISCONCEPTION: that any change to the front gives wrong answers; it only costs work. Or that nothing before the changed place can ever be reused (true here only because of the block size; the main line does say so).
6. FOLLOW: 4

## 5 Price of a cached token
1. LOST AT: None in the main line. In an aside ("Three conditions"): "you mark up to four places up to which the text shall be stored, or let it place one mark by itself. ... From each mark the server looks back over at most 20 pieces for a beginning it knows". What a mark looks like, and why looking back is needed, is missing; I had to read it three times.
2. UNEXPLAINED: "windows up to 100,000 tokens" at Haiku (does the price change above it?); "output" as a price column (guessable: tokens the model writes; "input" was defined in section 2).
3. EXPLAIN BACK: Providers bill tokens found in the cache at 1/10 to 1/40 of the input price; a write may cost 1.25 times. Calculation: without a cache, tokens read × input price: 329,508 × $4 a million = $1.32. With it, the last window's tokens × write price (22,609 × $5 = $0.11) plus the rest × cached price (306,899 × $0.20 = $0.06) = $0.17, about an eighth. Output is extra, $0.05. The square remains, only cheap; a front that changes makes you pay the write price for everything.
4. QUESTIONS:
   - "They cost a small part of the ordinary price": why not nothing, if the work is not done again? No reason given.
   - "with some providers they cost a little more than ordinary ones": why does storing cost extra?
   - "you pay the write price every time: more than without a cache": can I switch the cache off?
5. MISCONCEPTION: that the $0.17 was what finch cost; it is a sum at another model's prices (said in "Suppose" and in the aside).
6. FOLLOW: 4

## 6 Full window
1. LOST AT: None.
2. UNEXPLAINED: nothing in the main line.
3. EXPLAIN BACK: The window is full when the text sent plus the reply being written reaches the limit. Either the server refuses the text before a reply (12 tries) or the reply is cut in the middle (3). Changes on disk stay, so 2 of these 15 were solved. In all 15 the model had printed a sales journal, whose cut form took about half the room; nine ended after 2 to 6 replies, six after 17 to 31. A larger window helps, but its tokens are still read and paid for, and longer runs fill it too.
4. QUESTIONS:
   - "finch cannot do anything with it and ends the try": why not remove the big result and go on? (Only lesson 7 is hinted at, later.)
   - "models of December 2026 have up to a million tokens": why does finch's model run with 32,768?
   - "Before a reply: refused": lesson 2's check of the room before each reply, did finch not have it?
5. MISCONCEPTION: that the big journals are proved to have caused the 13 failures; the correction is only in the aside.
6. FOLLOW: 5

## 7 More text, worse work?
1. LOST AT (main line): "solved between 88 and 108: up to 9 in every 100 apart, or 9 points (lesson 3). So we cannot tell". The sentence before gives 99 against 108, a difference of 9 tries; now "9 points" appears, which is 20 tries of 230. The step "9 tries are 4 points, less than 9" is left to me, and the two nines look like the same number.
2. UNEXPLAINED: "score" ("less than half of their score": their score without the other text?); "strong model"; "with the text shortened at 167,000" (shortened how?; lesson 7's subject); "The thin line is the range" is explained in the caption.
3. EXPLAIN BACK: Context rot names the worry that more text makes a model do worse at the same task. It has been shown for questions about a text (11 of 13 models under half their score when the needed sentence shared no words with the question), but one study of agents on 15 long tasks found no measurable difference. Own test: 12,000 tokens of unrelated code in front, window larger by as much; 99 against 108 solved, within the gap between equal runs, so undecided. Tokens read went from 25.2 to 79.1 million, but 97% were cached, so computing hardly grew; still about $23 for the added text at Opus prices.
4. QUESTIONS:
   - "the unchanged finch ... solved between 88 and 108": then 108 is its best run; why compare with the best and not with the average?
   - "we cannot tell whether the added text did harm": how many tries would be needed to tell?
   - "with more text in the window, a model does worse": why would it?  No mechanism is offered.
5. MISCONCEPTION: "9 fewer is exactly the 9 points", or "so more text is harmless".
6. FOLLOW: 4

## 8 Choosing what goes in
1. LOST AT (main line): "$0.20 a million from the cache, $5 written, so $4.80 more for each token that is new again". It takes a stop to see that the later text would have been read at $0.20 anyway, that it is written once only, and that this one payment is set against a saving at each coming reply. One sentence saying "you pay once, you save at every reply" is missing.
2. UNEXPLAINED: "cases" in "595 of 1,289 cases" (cut results, to be inferred); "the middle try"; "batch" ("batches of the same finch", aside); "Aider" (only a name); in the note, "This was up to line 59 ... sed -n '59,99p'": why 59 again and why up to 99.
3. EXPLAIN BACK: Decide for each piece whether, how much and how long. (1) Read a part: the model asks for less, such as a grep that gives 1,296 characters instead of 20,000. (2) Cut the result: the program shows the first N characters and says so. 500 was clearly worse (28 solved); 2,000 (100) and 2,000 with a longer note (103) cannot be told from 108. No windows were full, but the model asked more often. With a note that says how to get the rest, repeats of the same call fell from 46% to 5%. finch still keeps 20,000, because the goal chosen beforehand did not improve. (3) Leave old results out: saved = tokens removed × replies to come × cached price; paid = tokens after it × (write price - cached price), once. Worth it if saved is larger: journal $0.036 against $0.003, first file $0.0002 against $0.101.
4. QUESTIONS:
   - "It keeps 20,000 characters and its short note": the same solved count, no full windows, fewer repeats, fewer tokens; why not take the longer note at 20,000? The page shows no such run.
   - "Leave old results out": does the model work worse when a result it relied on is gone? Only money is weighed.
   - "the first 2,000 and the path of a file with all of it": why the first part, when an error often stands at the end of an output?
5. MISCONCEPTION: that a shorter limit saves tokens; or that finch's choice shows 20,000 to be the best limit.
6. FOLLOW: 4 (the longest section, three moves, two tables and a side story about how to decide)

## Summary for later
1. LOST AT: None.
2. UNEXPLAINED: nothing new. "the better note" sits badly with section 8, which did not find it better at solving tasks.
3. EXPLAIN BACK: The model sees only what is sent. All is read again at each reply, so reading grows with the square; the unchanged beginning is not computed again and costs a tenth to a fortieth, but takes the same room. With the short limit and longer note, the opening task was solved in 3 of 5 tries instead of 1, with a search that gave 27 lines and a window of 3,526 tokens; five tries prove nothing. Something must one day go, which is lesson 7.
4. QUESTIONS:
   - "none of these five ran out of room": then why does finch go back to the setting in which three of them did?
   - "What should survive, and in which form?": open on purpose.
5. MISCONCEPTION: that the happy replay shows finch as it now works; it was made with a setting that finch does not keep.
6. FOLLOW: 5

# End
Three places most likely to make a newcomer give up:
1. Section 8, move 2 to move 3: four settings, 46% against 5%, then "finch keeps its short note" although the longer one looks better, then at once a price calculation. The thread (what should I do?) is hard to hold.
2. Section 7, "99 instead of 108" followed by "9 in every 100 apart, or 9 points": two different nines, and the conversion is left out.
3. Section 5, the aside "Three conditions that are easy to miss" (marks, 20 pieces). It can be skipped; in the main line the nearest is section 4's list of invisible ways to break the front, with "thousands of readers could share one front".

Single change that would help most: in section 8, open each move with one plain sentence of advice and its trade-off, and before the removal table say "you pay once for the text after it, you save at every reply still to come". (A close second, one line only: in section 7 write "9 tries of 230 are 4 points; equal runs differ by up to 9 points".)
