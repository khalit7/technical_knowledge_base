# Expert review, lesson 0, round 3 (changes only)

Method: my own robin forward pass (CPU), expert_l0/t6.py and t4.py; the guest's translator refitted on CPU, t5.py.

## Errors
1. **Section 6: "(Its total moves when "bone" is hidden because it reads what attention wrote.)"** This is less than half of the reason. The total goes from -4.25 to -2.79, a change of 1.46. The shares are divided by the spread of the finished vector, and that spread is itself larger with "bone" hidden (4.73 against 3.66). At the same spread the hidden total would be -3.61: about 0.8 of the change is this rescaling, about 0.6 is what the layers wrote differently. Correction: "(Its total moves when "bone" is hidden, partly because it reads what attention wrote and partly because the last normalisation divides by a different spread.)" The conclusion stands.
2. **Summary: "the feed-forward layers lean towards it as the commoner word anyway".** Section 6 says "likely"; here the cause is stated as fact. The evidence is a correlation of 0.80 over 16 words in ordinary openings, and only about 0.16 in our sentence. Correction: "lean towards it anyway, likely because it is the commoner word".

## Doubtful but defensible
- **What the cuts removed.** "This describes one model" and "One model is one model" are both gone, so nothing in the main line now limits section 6's findings to robin. Put one clause back after the control table: "This is one model and one kind of sentence."
- **"The translator finds it for 36%"** now stands in the main line without its baseline: 21% is reached before any block has run, and that is only in a closed aside. Add "(21% before any block has run)".
- "for 0.3% of the words": tokens, not words.
- "200 other story openings, no throwing": the filter excludes only "throw", "threw", "ball" and the 16 things. Six openings contain "catch" or "balls"; without them the averages do not change (-1.17, -1.78). Say "almost no throwing".

## Checked and correct
- Toy split: 1 x 2 = 2, 1.575 x 2 = 3.15, 1.198 x 2 = 2.40; sum 7.55.
- Robin: 4.44 - 4.25 - 0.05 = 0.14. All six numbers of the three-row table; "ate the" +8.45 and -3.54; averages -3.01, -2.57, -1.62, -0.92; 15 of 16.
- Heads A and B: without A's look the named thing rises for all 16; without B's it falls for all 16, by under 0.02 for exactly six. "Helps most" holds: B's 0.21 is the lowest of all 64 heads.
- Push figure: the starting row is drawn and named in the total; parts and gap agree within rounding for all 16 things.
- "Paris": my refit on the same 396,800 tokens gives 38th after 20 blocks, against 382nd with the plain lens.
- 15 and 25 points above the baselines.
- Section 2's three tables per head and a fourth that mixes match robin's four 512 x 512 tables per layer.
