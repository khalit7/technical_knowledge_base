# Lesson plan: 1, Tokens: how text is cut before a model sees it

Question: who chose the pieces a model reads, and what does the choice hide from it?
World: robin and its own 4,096-token tokenizer, on lesson 0's sentence; a toy of five words (dog, dogs, log, hot, hop) run by hand; guest Qwen2.5-0.5B-Instruct in sections 6 and 7.
Opening puzzle: " bone" is one token, " bones" is " b" + "ones". Answered at the end of section 3.

| # | Core idea | New names | By hand or measured | Visual |
|---|---|---|---|---|
| 1 | The token | token, vocabulary, tokenizer | 41 letters, 9 words and a comma, 10 tokens; 437 stories with an unseen word | one sentence cut three ways |
| 2 | Byte-pair encoding | merge, byte | 92 to 42 pieces in four merges | stepper; robin's merges on the sentence |
| 3 | Encoding | decoding | hog, hotdogs, " bones" | stepper; the reader's own text |
| 4 | Special tokens | -- | typed end token, 4 ids against 11 | the two traps |
| 5 | Vocabulary size | glitch token | nine sizes; 110 rows never used | bars of work |
| 6 | Hidden letters and digits | -- | 3 against 19 of 100; 13 against 14 of 24 | digits lined up; the two tests |
| 7 | Nearest neighbours (what this part does once trained) | cosine similarity | 69 of 70, 72 of 73; 6%, 95%, and 55%, 66%, 79% for other sums; 22, 22 and 3 of 35 with links blocked; 15% and 57% to 77% for robin's own split words | neighbours, king, split words by block, blocked links |

Left out on purpose (Advanced tab): WordPiece, Unigram, SentencePiece, pre-tokenizer patterns, padding and tying, the 2026 table, language comparison, byte-level models, training your own. Chat templates belong to the LLM training course.
Order of checks: lesson1/render_check.mjs, lesson1/check_l1_prose.py, check_data.py, check_stages.mjs, check_controls.mjs.
