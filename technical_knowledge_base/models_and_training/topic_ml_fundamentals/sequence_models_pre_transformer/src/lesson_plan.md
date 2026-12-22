# Lesson 13 (Sequence models before the transformer: carry a summary, then look back): the plan

2026-12-22. Course plan: `../../src/course.md` (row 13, a wider lesson). Numbers: `out/*.json`, written by `compute.py`; `check_numbers.py` checks the page against them. Needs lesson 8 (slopes multiply on the way back; the residual connection), tanh from lesson 7, sigmoid and softmax from lesson 1, embeddings from lesson 6 in one paragraph.

## Opening
Two messages with the same seven words and opposite answers. A model that counts words is right about two times in three, at best, on such an inbox. What must a model keep to tell them apart, and what if the word that matters stood forty words ago?

## Sections: question / instance / idea / wrong idea / figure
1. **Word counts**: the pair counted by hand; ceiling 0.35 + 0.65 / 2 = 0.675; neighbours 0.90, because a history has the same neighbours in both orders. Wrong: count longer runs. Figure: what the counter sees (choice).
2. **Embedding**: urgent 1, question -1, the rest 0; lists are learned like weights. Figure: the row of numbers.
3. **Recurrent network**: new = tanh(2 x old + word): 0.722 and -0.715. Then letters. Check yourself: it ignores "not". Trained: 1.000 in ten of ten. Figure: two lanes, stepped.
4. **Slopes through time**: a push of 0.01 at 0.9575 arrives as 0.0016; 0.0046 after 3 words, 7e-32 after 40. Safe and deaf. Measured after a search over step sizes: 10, 9, 0, 0 of ten learn at 20, 40, 80, 200 fillers. Wrong: too small a memory; trained on short messages it holds for 1,000 words. Asides: 1 - tanh squared and exploding; why Adam is not enough. Figures: the flat part of tanh, the slope along the sentence.
5. **LSTM**: one memory number, keep and add, by hand; the factor is the keep share; then the four names; GRU in two sentences. Measured with three starts of the keep gate. Better, not a cure. Figures: the memory stepped, slopes, every run as a dot.
6. **The bottleneck**: an order number through one list of 32 numbers. One decoder step by hand. Wrong: 32 numbers cannot hold it (more training moves the limit). Figures: what passes, every run.
7. **Attention**: question (2, 1), three states, by hand; the digits again; the memory test again; the 3D figure of the older page (stg-s2s); the cost. Aside: do shares explain? Figure: stepped.
8. **Order for attention**: parallel training; without places attention counts words (0.678), with places 0.998; what came back. The puzzle by hand: three words, two orders, without and with a list for the first place. Figures: waiting, the puzzle, five models.

**Build it**: the recurrence in NumPy against nn.RNN; an LSTM on the inbox; attention in three lines. **Close**: ideas, slogan, what to take when, terms, what is missing (attention lesson; lesson 14), interview.

## Advanced
The old Reading tab, whole, with its ids; A0 to A10 in the old order, A11 the lesson's runs. Corrected: the GRU's z (Chung, not Cho), the gradient that was "exactly zero" (only its 32-bit norm), attention "perfectly" (ten starts), two softened phrases.

## Letters
x the word's number or list, h the state, w, u, b the weights, t a word's place. No q (a probability in this course), no T.
