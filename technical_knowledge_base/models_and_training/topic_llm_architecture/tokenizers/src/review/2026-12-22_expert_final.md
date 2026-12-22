# Expert check, lesson 1, final polish

Every changed sentence was compared with the run outputs. No wrong number and no wrong conclusion. One sentence can be misread.

## Worth changing (wording, not a blocker)

**Section 7, opening of the split words.** "There, attention lets the last piece read the first, but also every later word. Which of them does the joining?"
This can be read as "the last piece also reads every later word", which attention does not allow.
Corrected: "There, attention lets the last piece read the first, and every later word can read both. Where does the joining happen?"

## Checked and correct

- **The 138 words:** 15% (last piece alone), 57% (first alone), 77% (both), after one block, against 432 other words. My own round 4 script gave the same three numbers. "So the last piece does take in the first, within one block" is what they support.
- **The aside:** a wrong first piece gives 9.1%, the mean of five shifts; my single random draw gave 8%. The two vectors added give 68%, whether or not they are scaled first; I had about 70% with the first piece banned as an answer. "Much of the join may be no more than collecting both pieces in one place" is suitably careful. 35 last pieces is right.
- **King:** " queen" 0.50 before and 0.58 after; " king" from 1 to 0.68. The wrong reason ("the step is small") is gone.
- **The changed sum:** 95% against 79%; colours are among the unrelated words; "probably" is kept.
- **Trust list:** guest, France to French 90 of 90, France to Paris 52 of 132, both with the input words not allowed, as the sentence before says.
- **Capitals:** setting the attention weight to 0 is what the mask does; "the joining happens at the last piece" follows from 22, 22 and 3.
- **Sources:** "the first 4 million tokens of the held-out stories" matches the script.
- **Sections 4, 5 and 6:** the chat example, the column title, " bone" against " b" + "ones" as an example of varied cuts, and Qwen3-1.7B named as the model of the letter test are all right.
- **Closing:** "takes in the piece before it" no longer says "must".

Checked by reading the script and its recorded output, not by a new run.

Clear to publish
