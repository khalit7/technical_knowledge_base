# Lesson 15 (Mutual information and contrastive bounds): the plan

2026-12-22. Course plan: `../../src/course.md` (row 15); world: `../../src/world/README.md`. Numbers: the world's `numbers.json` or `out/numbers.json` from `compute.py`; `check_numbers.py` checks the page against both.
A wider lesson: no later core lesson depends on it. The reader has lessons 0 to 14 (strictly needed: 14, 13, 12). Bits in sections 1 to 5, nats from section 6 on (it is a loss there).

## Opening
Lesson 14: the floor goes down when more context is read. By how much does the word before lower it? And a contrastive loss is said to measure this: two sensors share 5.41 nats, a batch of 16 reports 2.72. Nothing in the code is wrong. What can a batch of N certify?

## Sections: question / instance / idea / wrong idea / figure
1. **Conditional entropy**: what is left to ask once you know the other thing? The joint table in eighths. Next word given the word before: 1.5 and 1.5, average 1.5. Turned round, with different rows: 0.918, 1, 0.918, average 0.939. Wrong: "knowing always helps" (dog came: 1 bit, nothing saved). Stepper.
2. **Mutual information**: the surprise saved. 1.561 - 1.5 = 0.061; 1 - 0.939 = 0.061, the same both ways. 4% of the surprise. Wrong: "it says which causes which". In ML: real stories, at least about 1.75 nats. Stepper of bars.
3. **Mutual information as a KL**: how far from independence? Joint table against product table; ratios 2/3, 1, 4/3; two listeners. Never negative, 0 exactly when independent. Stepper.
4. **Correlation**: what does it miss? X = -1, 0, 1, Y = X squared: correlation 0, 0.918 bits. Stepper.
5. **Data processing inequality**: can a later step add information? A whispered yes or no: 0.531, then 0.320 bits. Reason in words, proof in an aside. Wrong: "a deep network creates information". Stepper.
6. **InfoNCE**: which of these N is the true partner? Heard cat, candidates sat and dog: 4 against 3, so 4/7, loss 0.560 (not sat and cat: its 0.405 is also a value of the bias formula). Score = ln of section 3's ratio. Lesson 13's cross-entropy with candidates as classes. Average over all games: 0.672; blind guess ln 2 = 0.693. Stepper.
7. **The contrastive bound**: what does the loss certify? Saved = ln N - loss = 0.0213, true 0.0425. Reason in three sentences (the other candidates know nothing; the place is a processing of the partner; a poor scorer saves less), proof in an aside. Expected loss only: one game "certifies" 0.134. Table N = 2 to 64: the loss rises, the bound tightens. Wrong: comparing losses across batch sizes. Figure.
8. **The ln N ceiling**: a loss is never below 0. Two sensors: 5.41 nats = ln 223.6 (the bell gets 224 times narrower). N = 16 reads 2.72. More batches do not help, a bigger batch does. CLIP: ln 32,768 = 10.4. Slogan. Stepper.
9. **Plug-in bias**: why not just count? Two coins thrown twice: 0.25 bits on average, true 0. KL cannot be negative, so luck only adds. Two ten-sided dice thrown 100 times: 0.48 nats. Why the formula's 0.405 is too low. The remedy: shuffle. Points to lesson 16. Stepper.

**Build it**: the table by code, both ways; the game in PyTorch with a batch, against the exact value; the stories: counted, shuffled, and saved by a model. **Summary**, **Interview** closed.

## Order
1 before 2 (what is left, then what is saved); 3 gives "0 only if independent", which 4 needs, and the ratio, which 6 uses as the score; 5 gives the reason for 7; 8 follows from 7 and "a loss is never negative"; 9 is the other way to measure, and fails upwards where 7 and 8 fail downwards.

## Letters
A and B the two things in sections 1 to 3 (a and b their values), X and Y two numbers in 4, X, Y, Z the whispers in 5, X and Y the word before and its partner from 7 on; p always the truth, no q on the Reading tab; N candidates in 6 to 8, n moments in 9; I and H as in lesson 14.
