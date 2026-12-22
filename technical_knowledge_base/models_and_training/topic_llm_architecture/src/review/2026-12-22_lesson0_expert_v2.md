# Expert review, lesson 0, round 2 (changes only)

Method: my own robin forward pass (CPU), expert_l0/t4.py; the guest's translator refitted on CPU, t5.py.

## Errors
1. **Section 2 caption: "The directions are the same for all 16 things".** True, but it hides that head B is not a general "read the thing" head. Stopping its look lowers the named thing by under 0.02 for 6 of the 16 (stick, toy, car, rope, box, cup), where B gives the thing only 0.05 to 0.16 of its weight. The effect is large (gap change 0.6 points or more) for 6: bone, fish, apple, cake, doll, leaf. heads.json also shows that silencing B completely raises the named thing for 10 of the 16. Head A is uniform: a clear rise in all 16. Correction: "Without A's look the named thing rises for all 16 things we tried; without B's it falls for all 16, but for six of them hardly at all."
2. **Section 6: "head B sits, the head whose look helps 'bone'".** Not the only one. Stopping the same look in block 7 head 3 gives 0.24, in block 8 head 1 0.29, in block 8 head 2 0.29. Correction: "a head whose look helps", or "the one that helps most".

## Doubtful but defensible
- "Head A read 'bone' back in block 5, but its reading did not help": the test shows only the effect of removal. "Removing its look helps 'bone'" matches section 2's caveat.
- "There the translator sees only the current word": for robin, also its place, since the position row is already added. Say "the current word (and, in robin, its place)".
- "Paris" 38th: added after round 3 began. My CPU refit on the same 396,800 tokens also gives 38th (plain lens 382nd).
- "'Ball' needs only 'threw' and what training left": supported. After "threw the" alone "ball" is first with 0.34, after "Tim threw the" 0.60. Context still matters: 0.08, though still first, after "Mom cooked dinner. Then Tim threw the".
- The push figure's line lists attention, feed-forward and the gap without the starting row, so +4.44 and -4.25 do not visibly make +0.14 there. Add the row's share.

## Does the control's conclusion follow?
Yes. The attention half: positive with the thing named in 16 of 16, negative with it hidden in 16 of 16. The feed-forward half: the lean is present without throwing, and -1.77 of -4.25 is about 40%, so "a good part" is fair. A second set of 200 openings from another part of the validation stories gives -0.89 and -1.56 for "bone". Rarity as "a likely reason" is worded correctly: over the 16 things the lean in ordinary openings follows log word frequency (correlation 0.80; 0.82 in the second set). It does not explain the totals in our sentence or after "ate the" (0.16, 0.15), so do not strengthen it.

## Checked and correct
- Heads for "bone": weights 0.667 and 0.614; 0.45 to 0.65 without A's look, to 0.21 without B's.
- "Both guesses need 'threw'".
- All eight numbers of the control table; averages -3.01, -2.57, -1.62, -0.92; 15 of 16.
- 4.44 - 4.25 - 0.05 = 0.14; +6.22 and 1.78.
- "It" leads after blocks 5 and 7; 241st, 36th.
- Robin's 25% and the guest's 21% against the stored outputs.
- Model sizes 5.8, 2.7, 4.3 million beside their losses.
- Sections 2, 5 and 6 agree on heads A and B; the summary agrees with section 6; the figure data match the runs.
