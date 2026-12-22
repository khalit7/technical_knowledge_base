# Expert review, lesson 0, v1

Method: own robin forward pass from the raw weights (CPU), scripts own.py, t1.py, t3.py in review_work/expert_l0/. It reproduces the page's robin sentence numbers. arXiv papers: abstracts only; the logit lens post and the circuits framework were not opened.

## Errors
1. **Section 2, the featured head works against "bone".** "it puts 0.667 of its weight on 'bone'", then "Does the answer really depend on 'bone'?", and section 5's "The head that looked at 'bone' is in block 5." Zero its output everywhere and "bone" RISES from 0.45 to 0.70 ("ball" falls 0.39 to 0.22). Stop only the last token from reading "bone" in this head: 0.65. Zeroing it raises the named thing in all 16 sentences. Block 5 attention pushes only +0.07. Fix: say so, or show block 8 head 4 (weight 0.61): stopping its read drops "bone" to 0.21 and "ball" leads. Caveat: knocking out one head can trigger compensation, so claim only the effect of removal.

2. **Section 2: "So 'threw' calls up the habit, and 'bone' speaks for this sentence."** Hiding "threw" also takes "bone" from 0.45 to 0.0007, so "bone" needs "threw" as well. Hiding "so" gives "bone" 0.13, "ball" 0.67. (Both are in robin.json.) Fix: "Both guesses need 'threw'; only 'bone' needs the word 'bone'."

3. **Section 6: feed-forward layers and the habit.** "A feed-forward layer ... reacts to it with what it learnt in training": the push is not specific to throwing. For bone minus ball the feed-forward total is -4.25 here, but also -2.79 with "bone" hidden, -3.54 after "so Tim ate the", -2.51 after "gave him the", and -1.74 on average over 150 ordinary story contexts ending in "the" (negative in 91%). Much of it is a standing lean against "bone", a rarer word ("ball" is about 15 times as frequent in training: 717 against 48 per million). Fix: add this control, or say "part of this push is there in any sentence". The attention half holds up: +4.44 with "bone" named, -0.35 with it hidden.

4. **Section 6: "What is left, 0.14".** 4.44 - 4.25 = 0.19; it is 0.14 only after the starting row's -0.05, given only in the closed aside. Say it here.

## Doubtful but defensible
- "Attention also never looks ahead": true of models that write left to right, not of attention in general (BERT-style encoders look both ways). Add "in a model like this".
- "After block 6, 'ball' leads ... Block 7 lifts it to 36th": omits that after blocks 5 and 7 the lens's first guess is "it" (0.14, 0.27), ahead of "ball". After block 7 "it" leads in 10 of the 16 sentences.
- The translator's no-context baseline is given for the guest (21%) but not for robin, where it is 25%; robin's 50% needs the same warning.
- "Are both kinds of layer needed? Small models of 5.8 million parameters": the cut models have 2.7M and 4.3M. This is disclosed only in a closed aside; add a clause to the text. One seed, but the gaps are large.
- Normalisation "is needed because a sum of many additions keeps growing": growth is one reason; stable training is the usual one.
- Advanced section 7, massive activations "are not what causes them": supported by both 2026 abstracts, but recent; "recent work finds" is safer.

## Checked and correct
- All toy arithmetic, including 0.922 without the feed-forward layer.
- Parameter table and shares; ids; 1.2, 27.9, 51.7, 82.9; 0.45 and 0.39; hide-a-word figure; lens guesses and ranks (2,590 to 1).
- The 16 things: "ball" first after block 6 in all; named thing first in 8, second behind "ball" in 8; signs of both push totals in all 16. +6.22 and 1.78.
- "People throw balls": after "threw the", "ball" follows 35% of the time in the first 120M training tokens, "bone" 0.16%.
- Against the stored outputs only, not rerun: lens and translator shares, Paris 382nd, continuation, 90% for "to", losses 2.28, 2.70, 3.70.
- Tuned lens matches its abstract. Corrected Advanced and Inside sentences match the abstracts of 2012.14913, 2603.05498, 2603.17771, 2405.02421 and 2402.07321.
