# Lesson 9, expert, last look

My replacements from round 3 are in, meaning unchanged. Two shortened sentences are now wrong.

## MUST

1. **§4, message 1** "In the first three we compared it with BM25 only, 173 against 167: we cannot tell." False: out.json has first-three ranges against MiniLM, bge-small and others too. On the 188, against MiniLM: +0.080 (0.038 to 0.126), surely better; against BM25: +0.032 (0.000 to 0.066).
   → "In the first three it is surely better than MiniLM, 173 against 158; against BM25, 173 against 167, we cannot tell."

2. **§6** "BM25's index has 99 words, so the lists are about four times as long". The index has far more words; 99 is the average number of different words per abstract (512,968 entries ÷ 5,183).
   → "BM25's index has 99 different words per abstract, so the lists are about four times as long"

## MAY

- **§8** "or with many more claims": can be read as more claims per second. → "or if many more test claims showed a difference".

## Checked and correct

- §3: the four groups and their means −0.08, −0.02, +0.02, +0.08.
- §5: −0.63, −0.39, 0.866, 0.32, the rest below 0; ln(1.866) = 0.62.
- §4 and §8: "too close to call"; no sure gain from the swap; 235 MB; 0.08 s; places 12, 1, 2, and 2 and 3 for the two other marked abstracts.
- The other shortened sentences say no more than was measured.
